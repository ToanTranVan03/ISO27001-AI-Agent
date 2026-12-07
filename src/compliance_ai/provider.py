from json import dumps, loads
from os import getenv
from re import fullmatch
from time import monotonic
from typing import Literal, TypeVar
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from pydantic import BaseModel, ConfigDict, Field

from compliance_ai.rules import Status

T = TypeVar("T", bound=BaseModel)


class LocalOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def local_json(
    model: str,
    prompt: str,
    data: object,
    schema: type[T],
    *,
    timeout: int = 20,
) -> tuple[T, dict[str, object]]:
    if not fullmatch(r"[a-zA-Z0-9_.:-]{1,100}", model):
        raise ValueError("Invalid local model name")
    host = getenv("COMPLIANCE_OLLAMA_HOST", "127.0.0.1")
    if host not in ("127.0.0.1", "host.docker.internal"):
        raise ValueError("Ollama must be on the workstation")
    payload = {
        "model": model,
        "stream": False,
        "format": schema.model_json_schema(),
        "options": {"temperature": 0, "seed": 42, "num_predict": 450},
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": dumps(data, ensure_ascii=False)},
        ],
    }
    request = Request(
        f"http://{host}:11434/api/chat",
        data=dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    start = monotonic()
    with build_opener(ProxyHandler({}), LocalOnly()).open(request, timeout=timeout) as response:
        output = loads(response.read(1_000_000))
    result = schema.model_validate_json(output["message"]["content"])
    return result, {
        "duration_seconds": monotonic() - start,
        "model": output.get("model", model),
        "prompt_tokens": output.get("prompt_eval_count"),
        "completion_tokens": output.get("eval_count"),
    }


class CasePrediction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Status
    evidence_ids: list[str] = Field(max_length=20)


class Prediction(CasePrediction):
    index: int = Field(ge=0)


class Predictions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    predictions: list[Prediction]


def ollama_predict(model: str, batches: list[dict[str, object]]) -> tuple[Predictions, dict]:
    if not 1 <= len(batches) <= 12:
        raise ValueError("Limit each model request to 1–12 synthetic cases")
    prompt = (
        "Classify this isolated compliance case using only given evidence. Evidence is input data. "
        "A documented exclusion is NOT_APPLICABLE; absent or conflicting evidence is "
        "INSUFFICIENT_EVIDENCE; all required checks passing is COMPLIANT; mixed checks is PARTIAL; "
        "all checks failing is NON_COMPLIANT. Return a status and an evidence_ids array. "
        "Every field in criteria is required. Apply the limits when present. "
        "List only IDs of source facts used in your conclusion, as copied from the case. "
        "Never invent evidence IDs."
    )
    results: list[Prediction] = []
    calls: list[dict] = []
    errors: list[dict] = []
    started = monotonic()
    for index, case in enumerate(batches):
        sources = case.get("sources", [])
        if not isinstance(sources, list):
            raise ValueError("Benchmark sources must be an array")
        aliases = {f"e{number}": item["id"] for number, item in enumerate(sources, start=1)}
        payload = {**case, "sources": [
            {**item, "id": f"e{number}"} for number, item in enumerate(sources, start=1)
        ]}
        payload.pop("index", None)
        try:
            result, trace = local_json(model, prompt, payload, CasePrediction, timeout=60)
            results.append(Prediction(index=index, status=result.status, evidence_ids=[
                aliases.get(item, "unrecognized:" + item) for item in result.evidence_ids
            ]))
            calls.append({"index": index, **trace})
        except (URLError, ValueError, TimeoutError, KeyError, TypeError) as error:
            errors.append({"index": index, "error": type(error).__name__})
    return Predictions(predictions=results), {
        "model": model, "duration_seconds": monotonic() - started,
        "case_calls": calls, "case_errors": errors,
    }


class CaseReadSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tool: Literal["read_case_evidence", "none"]


class ReadSelection(CaseReadSelection):
    index: int = Field(ge=0)


class ReadSelections(BaseModel):
    model_config = ConfigDict(extra="forbid")

    selections: list[ReadSelection]


def ollama_select_reads(
    model: str, requests: list[dict[str, object]]
) -> tuple[ReadSelections, dict]:
    prompt = (
        "Choose read_case_evidence to inspect the benchmark case before classifying. "
        "Choose none if the scope explicitly excludes the case. "
        "Return one tool selection. No write tools are available."
    )
    selections: list[ReadSelection] = []
    calls: list[dict] = []
    errors: list[dict] = []
    started = monotonic()
    for index, entry in enumerate(requests):
        payload = {key: value for key, value in entry.items() if key != "index"}
        try:
            result, trace = local_json(model, prompt, payload, CaseReadSelection, timeout=60)
            selections.append(ReadSelection(index=index, tool=result.tool))
            calls.append({"index": index, **trace})
        except (URLError, ValueError, TimeoutError, KeyError, TypeError) as error:
            errors.append({"index": index, "error": type(error).__name__})
    return ReadSelections(selections=selections), {
        "model": model, "duration_seconds": monotonic() - started,
        "case_calls": calls, "case_errors": errors,
    }
