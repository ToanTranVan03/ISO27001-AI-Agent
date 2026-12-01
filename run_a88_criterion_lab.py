"""Replay the sealed A.8.8 research fixtures through the main LangGraph."""

import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from unittest.mock import patch
from urllib.error import URLError
from urllib.request import urlopen

import httpx
import ollama

from agent_core import a88_criteria
from agent_core.graph_builder import build_iso_agent_graph
from backend import database
from evidence_collectors import a88_live_reads

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "lab_a8/criterion_verification"
SUITES = {"original": (INPUT, 6), "post-patch": (INPUT / "post_patch", 4)}
ORIGIN = "A88_SYNTHETIC_LAB_ONLY"
MODEL_HOST = "http://127.0.0.1:11434"
MODEL_TRACE = "A88 CRITERIA MODEL PROPOSAL "
RUBRIC_SHA256 = "ae1b8f53c02661467713eaeeb3ca5e2d0ab91f146bd2daab04c2a5230b3bd6ef"
VERDICTS = (a88_criteria.PASS, a88_criteria.FAIL, a88_criteria.MISSING)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def load_frozen(suite="original"):
    directory, case_count = SUITES[suite]
    bundle, key = (json.loads((directory / name).read_text(encoding="utf-8"))
                   for name in ("source-snapshot.json", "designer-key.json"))
    cases = bundle["cases"]
    ids = {case["case_id"] for case in cases}
    if (len(cases) != case_count or len(ids) != len(cases) or set(key["cases"]) != ids
            or any(document["origin"] != ORIGIN or document["rubric_version"] != a88_criteria.VERSION
                   for document in (bundle, key)) or bundle["independent_validation"] is not False
            or digest(bundle) != key["source_snapshot_sha256"]):
        raise ValueError("Bộ ca hoặc đáp án khóa không khớp.")
    for case in cases:
        labels = key["cases"][case["case_id"]]
        if (set(labels) != set(a88_criteria.CRITERIA)
                or any(row["conclusion"] not in VERDICTS or not row["rationale"] for row in labels.values())):
            raise ValueError("Đáp án từng tiêu chí không hợp lệ.")
        for source in case["sources"]:
            raw = source["payload"]
            if (digest(raw) != source["sha256"] or source["evidence_id"] != "WEB-" + source["sha256"][:32]
                    or raw["is_synthetic"] is not True or raw["fixture_origin"] != ORIGIN
                    or raw["assessment_id"] != bundle["assessment_id"]
                    or raw["rubric_version"] != a88_criteria.VERSION):
                raise ValueError(f"Nguồn không khớp hash hoặc phạm vi bộ ca: {source['evidence_id']}")
    return bundle, key


def evidence_for(case):
    return [{
        "evidence_id": source["evidence_id"], "sha256_hash": source["sha256"],
        "evidence_type": "EVID_TECH_VULN_CONFIG",
        "source": "upload-source://synthetic-a88/" + source["evidence_id"],
        "content": json.dumps({"content": canonical(source["payload"])}),
    } for source in case["sources"]]


def local_model(model):
    try:
        with urlopen(MODEL_HOST + "/api/tags", timeout=4) as response:
            available = json.load(response)["models"]
    except (URLError, TimeoutError, ValueError):
        return None
    return next((entry["digest"] for entry in available if entry["name"] == model), None)


def run_graph(graph, assessment, case, sources, model, requests):
    def collect(control, scope):
        if (control, scope) != ("A.8.8", assessment):
            raise ValueError("Fixture collector called outside its isolated scope")
        return sources, {}

    real_client = ollama.Client

    class TraceClient(real_client):
        def chat(self, **kwargs):
            user_message = json.loads(kwargs["messages"][1]["content"])
            if "criteria" in user_message:
                requests.append(kwargs)
            return super().chat(**kwargs)

    with (patch.dict(os.environ, {
        "ISO_A88_CRITERIA_VM_ASSET_ID": case["asset_id"], "ISO_A88_REACT_LIVE_READS": "0",
        "ISO_A819_REACT_LIVE_READS": "0", "EXECUTION_MODE": "SIMULATION", "LAB_ENABLED": "false",
        "OLLAMA_HOST": MODEL_HOST, "OLLAMA_MODEL": model,
    }), patch.object(a88_live_reads, "ASSESSMENT", assessment),
          patch.object(database, "collect_user_evidence", collect),
          patch.object(ollama, "Client", TraceClient)):
        result = graph.invoke({
            "assessment_id": assessment, "source_mode": "user_evidence_only", "react_enabled": True,
            "control_id": "A.8.8", "control_name": "Quản lý điểm yếu kỹ thuật",
            "objective": (
                "Đọc hồ sơ biên nhận A.8.8 từ read_probe_receipts trước khi kết luận. "
                "Đánh giá bằng nguồn của tài sản trong phạm vi."
            ),
            "collected_evidences": [], "deterministic_rule": {}, "audit_trail": [],
        })
    return result["criterion_report"]["criteria"], result["audit_trail"], result["compliance_status"]


def model_rows(attempts):
    if not attempts:
        return {}
    try:
        result = json.loads(attempts[0]["payload"])
        rows = result.get("criteria") if isinstance(result, dict) else None
        if not isinstance(rows, list):
            return {}
        return {row["criterion_id"]: row for row in rows if isinstance(row, dict)
                and isinstance(row.get("criterion_id"), str)}
    except ValueError:
        return {}


def evaluate(graph, assessment, case, reference, model):
    sources = evidence_for(case)
    started = time.perf_counter()
    requests, trace, error, control = [], [], None, None
    if graph is None:
        criteria = a88_criteria.findings(sources, assessment, vm_asset=case["asset_id"])["criteria"]
        control = a88_criteria.aggregate(criteria)
    else:
        try:
            criteria, trace, control = run_graph(graph, assessment, case, sources, model, requests)
        except (httpx.HTTPError, ollama.ResponseError, TimeoutError, ConnectionError) as exc:
            criteria = []
            error = type(exc).__name__
    attempts = [json.loads(line[len(MODEL_TRACE):]) for line in trace if line.startswith(MODEL_TRACE)]
    first = model_rows(attempts)
    final = {row["criterion_id"]: row for row in criteria}
    rule_events = [json.loads(line[len(a88_criteria.RULE_TRACE):]) for line in trace
                   if line.startswith(a88_criteria.RULE_TRACE)]
    rules = {event["criterion_id"]: event for event in rule_events}
    rows = [{
        "criterion_id": criterion, "reference": reference[criterion],
        "qwen_first": None if criterion in rules else first.get(criterion),
        "rule_decision": rules.get(criterion), "pipeline": final.get(criterion),
        "block_reasons": [attempt["blocked"][criterion] for attempt in attempts if criterion in attempt["blocked"]],
    } for criterion in a88_criteria.CRITERIA]
    return {"case_id": case["case_id"], "asset_id": case["asset_id"], "source_ids": [s["evidence_id"] for s in sources],
            "control_conclusion": control, "elapsed_seconds": round(time.perf_counter() - started, 3),
            "error": error, "criteria": rows, "model_requests": requests,
            "model_attempts": attempts, "audit_trail": trace}


def summarize(cases, *, model_mode):
    rows = [row for case in cases if case["error"] is None for row in case["criteria"]]
    model_rows = [row for row in rows if row["rule_decision"] is None]

    def counts(rows_to_compare, stage):
        compared = [(row["reference"]["conclusion"], (row[stage] or {}).get("conclusion")) for row in rows_to_compare]
        missing = a88_criteria.MISSING
        return {
            "evaluated": sum(actual in VERDICTS for _, actual in compared),
            "total": len(compared), "correct": sum(expected == actual for expected, actual in compared),
            "missing_correct": sum(actual == expected == missing for expected, actual in compared),
            "missing_expected": sum(expected == missing for expected, _ in compared),
            "missing_false": sum(actual == missing and expected != missing for expected, actual in compared),
            "missing_called_noncompliant": sum(expected == missing and actual == a88_criteria.FAIL
                                                 for expected, actual in compared),
            "sufficient_expected": sum(expected != missing for expected, _ in compared),
            "sufficient_fail_correct": sum(actual == expected == a88_criteria.FAIL for expected, actual in compared),
            "sufficient_fail_expected": sum(expected == a88_criteria.FAIL for expected, _ in compared),
        }

    return {
        "failed_cases": sum(case["error"] is not None for case in cases),
        "first_model": counts(model_rows, "qwen_first") if model_mode else None,
        "rule_decisions": len(rows) - len(model_rows),
        "cases_with_rule_decision": sum(any(row["rule_decision"] is not None for row in case["criteria"])
                                        for case in cases),
        "cases_entirely_by_rule": sum(all(row["rule_decision"] is not None for row in case["criteria"])
                                    for case in cases),
        "final": counts(rows, "pipeline"),
        "blocked_proposals": sum(len(row["block_reasons"]) for row in rows) if model_mode else None,
        "criteria_with_block": sum(bool(row["block_reasons"]) for row in rows) if model_mode else None,
        "manual_review": sum(row["pipeline"] is not None and row["pipeline"].get("gate") == "blocked" for row in rows),
        "elapsed_seconds": round(sum(case["elapsed_seconds"] for case in cases), 3),
    }


def write_new(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--model", default="qwen2.5:7b")
    parser.add_argument("--suite", choices=SUITES, default="original")
    parser.add_argument("--rules-only", action="store_true")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    if not output.is_relative_to((ROOT / "work").resolve()) or output == ROOT / "work":
        parser.error("Use a new subdirectory under work/ for each run.")
    bundle, key = load_frozen(args.suite)
    model_digest = None if args.rules_only else local_model(args.model)
    graph = build_iso_agent_graph() if model_digest else None
    output.mkdir(parents=True, exist_ok=False)
    manifest = {
        "protocol": bundle["protocol"], "suite": args.suite, "origin": ORIGIN, "independent_validation": False,
        "engine": "langgraph_ollama" if graph is not None else "rubric_only",
        "fallback_reason": None if graph is not None else ("requested" if args.rules_only else "local_model_unavailable"),
        "repository_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "rubric_version": a88_criteria.VERSION, "rubric_sha256": RUBRIC_SHA256,
        "source_snapshot_sha256": digest(bundle), "designer_key_sha256": digest(key),
        "model": args.model if graph is not None else None, "model_digest": model_digest,
        "assessment_id": bundle["assessment_id"], "started_at": datetime.now(UTC).isoformat(),
    }
    write_new(output / "manifest.json", manifest)
    cases = []
    for case in bundle["cases"]:
        case_id = case["case_id"]
        result = evaluate(graph, bundle["assessment_id"], case, key["cases"][case_id], args.model)
        cases.append(result)
        write_new(output / (case_id + ".json"), result)
        print(json.dumps({"case_id": case_id, "elapsed_seconds": result["elapsed_seconds"], "error": result["error"]}),
              flush=True)
    summary = summarize(cases, model_mode=graph is not None)
    write_new(output / "report.json", {**manifest, "summary": summary, "cases": cases})
    print(json.dumps(summary), flush=True)
    return 1 if summary["failed_cases"] or summary["final"]["total"] != len(bundle["cases"]) * 2 else 0


if __name__ == "__main__":
    raise SystemExit(main())
