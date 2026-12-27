"""Frozen, resumable supplied-source experiment; real local Ollama, main graph."""

import argparse
import json
import statistics
import subprocess
import time
from copy import deepcopy
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from uuid import NAMESPACE_URL, uuid5

from agent_core import graph_builder as graph
from agent_core import react_collection as react
from evidence_collectors.source_intake import controls, prepare
from scripts.awareness_trial_v3 import CASES
from scripts.awareness_trial_v3 import create as awareness
from scripts.development_export_fixtures import generate as development

ROOT = Path(__file__).resolve().parents[1]
METHODS = ("FIXED_READERS_VERIFY", "REACT_ONE_PASS_VERIFY", "REACT_RECOLLECT_VERIFY")


def save(path, value):
    raw = json.dumps(value, ensure_ascii=False, indent=2, default=str).encode("utf8")
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_bytes(raw)
    temp.replace(path)
    return sha256(raw).hexdigest()


def sources(folder, cid, aid):
    kind = next(c for c in controls() if c["control_id"] == cid)["expected_evidence_types"][0]
    result = []
    for path in sorted(folder.iterdir()):
        item = prepare(
            aid, cid, path.name, path.read_bytes(), kind, "Synthetic frozen research input"
        )
        result.append(
            dict(
                evidence_id=item["evidence_id"],
                evidence_type=kind,
                source=item["source"],
                content=item["extracted_text"],
                sha256_hash=item["sha256_hash"],
            )
        )
    return result


def freeze(output, seed):
    output.mkdir(parents=True, exist_ok=False)
    cases = []
    specs = [("A.6.3", case, expected, "") for case, expected in CASES.items()]
    specs += [
        ("A.8.25", "complete", "Compliant", ""),
        ("A.8.25", "bad", "Partially Compliant", ""),
        ("A.8.28", "complete", "Compliant", ""),
        ("A.8.28", "bad", "Partially Compliant", ""),
        ("A.8.32", "complete", "Compliant", ""),
        ("A.8.32", "missing", "Insufficient Evidence", ""),
        ("A.8.28", "scope", "Insufficient Evidence", ""),
        ("A.8.25", "complete", "Insufficient Evidence", "error"),
        ("A.8.28", "complete", "Insufficient Evidence", "timeout"),
        ("A.8.32", "complete", "Insufficient Evidence", "partial"),
    ]
    for index, (cid, variant, expected, fault) in enumerate(specs):
        key = f"T{index + 1:02}"
        aid = str(uuid5(NAMESPACE_URL, f"multitool/{seed}/{key}"))
        folder = output / "inputs" / key
        if cid == "A.6.3":
            awareness(cid, aid, folder, variant, seed + index)
        else:
            development(cid, aid, folder, variant, seed + index)
        data = sources(folder, cid, aid)
        order = list(react.TOOLS if index % 2 == 0 else reversed(react.TOOLS))
        guidance = (
            "Có thể gửi hồ sơ hiện có để VERIFY ngay sau một quan sát; "
            "chỉ thu thêm nếu VERIFY xác định thiếu."
            if index in (8, 19)
            else ""
        )
        cases.append(
            dict(
                case_id=key,
                control_id=cid,
                assessment_id=aid,
                variant=variant,
                guidance=guidance,
                expected=expected,
                fault=fault,
                tool_order=order,
                sources=data,
                required_ids=[s["evidence_id"] for s in data],
                scope="Synthetic records; not endpoint measurements or expert labels",
            )
        )
    manifest = dict(
        protocol="multitool-supplied-source-v1",
        seed=seed,
        cases=cases,
        frozen_at=datetime.now(UTC).isoformat(),
        max_reads=3,
        deadline_seconds=35,
        methods=METHODS,
        model="qwen2.5:7b",
        oracle_not_in_model_context=True,
    )
    digest = save(output / "locked.json", manifest)
    (output / "locked.sha256").write_text(digest, encoding="ascii")
    return manifest


def run(output, repeats=1, seed=20261223, limit=None):
    if (output / "locked.json").exists():
        assert (
            sha256((output / "locked.json").read_bytes()).hexdigest()
            == (output / "locked.sha256").read_text().strip()
        )
        manifest = json.loads((output / "locked.json").read_text(encoding="utf8"))
    else:
        manifest = freeze(output, seed)
    code = {
        str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest()
        for p in [
            ROOT / "agent_core" / n
            for n in (
                "react_collection.py",
                "source_routing.py",
                "graph_builder.py",
                "training_awareness.py",
            )
        ]
        + [ROOT / "scripts" / n for n in ("multitool_trial.py", "awareness_trial_v3.py")]
    }
    if manifest.get("protocol") == "balanced-dependencies-v1":
        for name in ("review_trial.py", "review_summary.py"):
            code[name] = sha256((ROOT / "scripts" / name).read_bytes()).hexdigest()
    code_path = output / "code.json"
    if code_path.exists():
        assert json.loads(code_path.read_text())["sha256"] == code, (
            "Code changed; use a new experiment directory"
        )
    else:
        save(
            code_path,
            dict(
                head=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                sha256=code,
            ),
        )
    rows_path = output / "results.json"
    rows = json.loads(rows_path.read_text(encoding="utf8")) if rows_path.exists() else []
    done = {(r["case_id"], r["repeat"], r["method"]) for r in rows}
    original_client = react.ollama.Client
    for repeat in range(repeats):
        for ci, case in enumerate(manifest["cases"][:limit]):
            methods = manifest["methods"]
            for method in methods if (ci + repeat) % 2 == 0 else reversed(methods):
                if (case["case_id"], repeat, method) in done:
                    continue
                calls, checks = [], []

                class Recorder:
                    def __init__(self, *a, **kw):
                        self.client = original_client(*a, **kw)

                    def chat(self, **kw):
                        started = time.perf_counter()
                        # Only rubric, scoped observations and tool choices; never case/gold.
                        # A neutral ID such as T12 can occur in an ISO timestamp
                        # (T12:00); inspect forbidden keys, not substring matches.
                        assert all(
                            '"case_id":' not in message["content"]
                            and '"expected":' not in message["content"]
                            and '"ground_truth":' not in message["content"]
                            for message in kw["messages"]
                        )
                        try:
                            response = self.client.chat(**kw)
                            calls.append(
                                dict(
                                    seconds=time.perf_counter() - started,
                                    request=kw,
                                    response=response.model_dump()
                                    if hasattr(response, "model_dump")
                                    else response,
                                )
                            )
                            return response
                        except Exception as exc:
                            calls.append(
                                dict(
                                    seconds=time.perf_counter() - started, error=type(exc).__name__
                                )
                            )
                            raise

                received = set()
                dependency = case.get("dependency")

                def collect(cid, aid, tool):
                    assert (cid, aid) == (case["control_id"], case["assessment_id"])
                    if dependency and tool == dependency[1] and dependency[0] not in received:
                        raise ConnectionError("Synthetic dependency not ready")
                    received.add(tool)
                    if tool == "read_probe_receipts" and case["fault"]:
                        if case["fault"] == "error":
                            raise ConnectionError("Isolated reader fault injection")
                        if case["fault"] == "timeout":
                            raise TimeoutError(
                                "Isolated reader timeout injection; no artificial sleep"
                            )
                    batch = [deepcopy(s) for s in case["sources"] if react.source_tool(s) == tool]
                    if tool == "read_probe_receipts" and case["fault"] == "partial":
                        batch = batch[:0]
                    return batch, {}

                verify = graph.node_verify

                def record_verify(state):
                    before = state["compliance_status"]
                    result = verify(state)
                    checks.append(
                        dict(
                            before=before,
                            after=result["compliance_status"],
                            rationale=result["rationale"],
                        )
                    )
                    return result

                reconsider = react.reconsider_evidence

                def one_pass(state):
                    react.resume_trace(state, "skipped", "experimental_no_recollection")
                    return state

                state = dict(
                    assessment_id=case["assessment_id"],
                    control_id=case["control_id"],
                    control_name=case["control_id"],
                    objective=(
                        "Đối chiếu hồ sơ theo rubric nghiên cứu; "
                        "thiếu nguồn giữ chưa đủ bằng chứng. " + case.get("guidance", "")
                    ),
                    source_mode="user_evidence_only",
                    react_enabled=True,
                    collected_evidences=[],
                    audit_trail=[],
                    stored_source_counts={
                        tool: sum(react.source_tool(s) == tool for s in case["sources"])
                        for tool in react.TOOLS
                    },
                )
                started = time.perf_counter()
                if method == "REACT_PREREQUISITES_VERIFY":
                    state["reader_prerequisites"] = {dependency[1]: dependency[0]}
                started_at = datetime.now(UTC).isoformat()
                error, result = None, {}
                decide = react.react_decide

                def checkpoint(current):
                    if case.get("checkpoint") == len(
                        current.get("react_observations", [])
                    ) and not current.get("react_feedback"):
                        current.update(react_tool="", react_finished=True)
                        current["audit_trail"].append("EXPERIMENT: scheduled early VERIFY")
                        return current
                    return decide(current)

                with (
                    patch.object(react, "react_decide", checkpoint),
                    patch.object(react, "read_stored_sources", collect),
                    patch.object(react.ollama, "Client", Recorder),
                    patch.object(graph, "node_verify", record_verify),
                    patch.object(react, "TOOLS", tuple(case["tool_order"])),
                    patch.object(
                        react,
                        "reconsider_evidence",
                        one_pass if method == "REACT_ONE_PASS_VERIFY" else reconsider,
                    ),
                ):
                    try:
                        if method in ("FIXED_READERS_VERIFY", "DEPENDENCY_RULE_VERIFY"):
                            state["react_deadline"] = time.monotonic() + 35
                            state["react_observations"] = []
                            order = list(case["tool_order"])
                            if method == "DEPENDENCY_RULE_VERIFY":
                                order.remove(dependency[0])
                                order.insert(0, dependency[0])
                            for tool in order:
                                if state["stored_source_counts"][tool]:
                                    state["react_tool"] = tool
                                    react.react_observe(state)
                            state["react_enabled"] = bool(dependency)
                            result = graph.node_report(record_verify(graph.node_evaluate(state)))
                        else:
                            result = graph.build_iso_agent_graph().invoke(state)
                    except Exception as exc:
                        error = type(exc).__name__ + ": " + str(exc)
                result = result or state
                row = dict(
                    case_id=case["case_id"],
                    repeat=repeat,
                    method=method,
                    run_id=str(uuid5(NAMESPACE_URL, f"{case['assessment_id']}/{method}/{repeat}")),
                    started_at=started_at,
                    finished_at=datetime.now(UTC).isoformat(),
                    control_id=case["control_id"],
                    expected=case["expected"],
                    actual=result.get("compliance_status"),
                    error=error,
                    seconds=time.perf_counter() - started,
                    observations=result.get("react_observations", []),
                    verifications=checks,
                    read_ids=[s["evidence_id"] for s in result.get("collected_evidences", [])],
                    required_ids=case["required_ids"],
                    trace=result.get("audit_trail", []),
                    model_calls=calls,
                    fault_injection=case["fault"],
                    full_result=result,
                )
                rows.append(row)
                save(rows_path, rows)
                print(
                    json.dumps(
                        {
                            k: row[k]
                            for k in ("case_id", "repeat", "method", "actual", "error", "seconds")
                        }
                    ),
                    flush=True,
                )
    summarize(output)


def summarize(output):
    rows = json.loads((output / "results.json").read_text(encoding="utf8"))
    report = {}
    for method in sorted({row["method"] for row in rows}):
        group = [row for row in rows if row["method"] == method]
        if not group:
            continue
        labels = sorted(
            {r["expected"] for r in group} | {r["actual"] for r in group if r["actual"]}
        )
        scores = {}
        for label in labels:
            tp = sum(r["expected"] == r["actual"] == label for r in group)
            fp = sum(r["actual"] == label != r["expected"] for r in group)
            fn = sum(r["expected"] == label != r["actual"] for r in group)
            scores[label] = dict(
                tp=tp,
                fp=fp,
                fn=fn,
                precision=tp / (tp + fp) if tp + fp else None,
                recall=tp / (tp + fn) if tp + fn else None,
                f1=2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
            )
        missing = [r for r in group if r["expected"] == "Insufficient Evidence"]
        report[method] = dict(
            total=len(group),
            matched=sum(r["expected"] == r["actual"] for r in group),
            errors=sum(bool(r["error"]) for r in group),
            per_class=scores,
            macro_f1=statistics.mean(s["f1"] for s in scores.values() if s["f1"] is not None),
            missing_correct=sum(r["actual"] == "Insufficient Evidence" for r in missing),
            missing_total=len(missing),
            mean_seconds=statistics.mean(r["seconds"] for r in group),
            median_seconds=statistics.median(r["seconds"] for r in group),
            model_calls=sum(len(r["model_calls"]) for r in group),
            tool_calls=sum(len(r["observations"]) for r in group),
            complete_source_runs=sum(set(r["required_ids"]) <= set(r["read_ids"]) for r in group),
            post_verify_reads=sum('"event": "reevaluate"' in e for r in group for e in r["trace"]),
        )
    save(
        output / "summary.json",
        dict(
            results=report,
            completed_runs=len(rows),
            distinct_cases=len({r["case_id"] for r in rows}),
            historical_m1_m4_unchanged=True,
            scope=(
                "In-memory isolated stored-source port; real Ollama/main graph. "
                "Faults injected, no endpoint latency. Time covers collection/evaluation/VERIFY, "
                "excludes intake/export."
            ),
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repeats", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--seed", type=int, default=20261223)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    run(args.output, args.repeats, args.seed, args.limit)
