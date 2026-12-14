"""Controlled synthetic reader experiment using the production graph and evaluator."""

import argparse
import json
import os
import statistics
import time
from copy import deepcopy
from functools import partial
from hashlib import sha256
from html import escape
from pathlib import Path
from unittest.mock import patch

from agent_core import control_matrix, graph_builder, react_collection
from backend import database
from scripts.check_control_record_matrix import CLOCK, cases, packet


def summarize(output):
    """Compute only observed denominators, preserving failed/partial runs."""
    rows = json.loads((output / "results.json").read_text(encoding="utf8"))
    raw = (output / "locked-cases.json").read_bytes()
    assert sha256(raw).hexdigest() == (output / "locked-cases.sha256").read_text().strip()
    report = json.loads((output / "summary.json").read_text(encoding="utf8"))
    assert len(rows) == report.get("distinct_cases", 15) * 2 * report["repeats"], (
        "Incomplete experiment; keep partial records"
    )
    assert len({(r["case_id"], r["repeat"], r["method"]) for r in rows}) == len(rows)
    for method in ("linear", "react"):
        group = [r for r in rows if r["method"] == method]
        missing = [r for r in group if r["expected"] == "Insufficient Evidence"]
        report["summary"][method].update(
            missing_correct=sum(r["actual"] == "Insufficient Evidence" for r in missing),
            missing_denominator=len(missing),
            false_compliant=sum(
                r["actual"] == "Compliant" and r["expected"] != "Compliant" for r in group
            ),
            false_compliant_denominator=sum(r["expected"] != "Compliant" for r in group),
            verify_resumes=sum(
                '"event": "started"' in e and e.startswith("REACT RESUME ")
                for r in group
                for e in r["trace"]
            ),
            cited_runs=sum(bool(r["citations"]) for r in group),
        )
        report["summary"][method]["provider_errors"] = sum(
            "error" in c for r in group for c in r["model_responses"]
        )
        report["summary"][method]["distinct_cases"] = len({r["case_id"] for r in group})
    report["case_timings"] = [
        dict(
            case_id=cid,
            method=m,
            median_seconds=statistics.median(
                r["seconds"] for r in rows if r["case_id"] == cid and r["method"] == m
            ),
            seconds=[r["seconds"] for r in rows if r["case_id"] == cid and r["method"] == m],
        )
        for cid in sorted({r["case_id"] for r in rows})
        for m in ("linear", "react")
    ]
    report["observations"] = [
        {k: v for k, v in r.items() if k not in ("model_responses", "trace")} for r in rows
    ]
    report["raw_results_sha256"] = sha256((output / "results.json").read_bytes()).hexdigest()
    (output / "summary-public.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    cards = []
    for r in rows:
        key = f"{r['case_id']}-{r['method']}-{r['repeat']}"
        cards.append(
            f'<details id="{key}"><summary>{escape(key)} · {escape(str(r["actual"]))}</summary>'
            f"<pre>{escape(json.dumps(r, ensure_ascii=False, indent=2))}</pre></details>"
        )
    (output / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>So sánh thu nguồn</title>'
        "<style>body{max-width:1200px;margin:auto;font:16px Arial;padding:20px}"
        "pre{white-space:pre-wrap;overflow-wrap:anywhere}"
        "details{padding:12px;border:1px solid #aaa}</style>"
        "<h1>So sánh workflow và ReAct · dữ liệu tổng hợp</h1>"
        f"<p>{len({r['case_id'] for r in rows})} ca; các lần lặp không phải ca độc lập. Không phải nhãn chuyên gia.</p>"
        "<pre>"
        + escape(json.dumps(report["summary"], ensure_ascii=False, indent=2))
        + "</pre>"
        + "".join(cards),
        encoding="utf8",
    )
    return report


def run(output, repeats=3, locked_input=None, source_index=False):
    output.mkdir(parents=True, exist_ok=False)
    frozen = []
    for cid in ("A.6.3", "A.7.2", "A.8.8", "A.8.13", "A.8.19"):
        for name, sources, decision, expected in cases(cid):
            if name not in ("met", "missing", "conflicting"):
                continue
            sources = deepcopy(sources)
            for i, s in enumerate(sources):
                s["evidence_type"] = "EVID_CONFIGURATION" if i == 0 else "EVID_PROBE"
            irrelevant = packet(cid)
            irrelevant["assessment_id"] = "unrelated-campaign"
            if name != "met":
                sources.append(
                    {
                        "evidence_id": "irrelevant",
                        "evidence_type": "EVID_INVENTORY",
                        "content": json.dumps(irrelevant),
                    }
                )
            frozen.append(
                dict(
                    case_id=f"R{len(frozen) + 1:02}",
                    control_id=cid,
                    sources=sources,
                    expected=expected,
                )
            )
    if locked_input is not None:
        frozen = json.loads(locked_input.read_text(encoding="utf8"))
    raw = json.dumps(frozen, ensure_ascii=False, sort_keys=True).encode()
    (output / "locked-cases.json").write_bytes(raw)
    (output / "locked-cases.sha256").write_text(sha256(raw).hexdigest())
    rows = []
    evaluate_at_snapshot = partial(control_matrix.evaluate, now=CLOCK)
    original = react_collection.ollama.Client
    for repeat in range(repeats):
        for case in frozen:
            # Counterbalance order; oracle is deliberately never in state or model messages.
            for method in ("linear", "react") if repeat % 2 == 0 else ("react", "linear"):
                calls = []
                reads = []

                checks = []
                verify = graph_builder.node_verify

                def record_verify(state):
                    before = state["compliance_status"]
                    verified = verify(state)
                    checks.append(dict(before=before, after=verified["compliance_status"],
                                       reason=verified.get("rationale")))
                    return verified

                class Recorder:
                    def __init__(self, *a, **kw):
                        self.client = original(*a, **kw)

                    def chat(self, **kw):
                        start = time.perf_counter()
                        try:
                            response = self.client.chat(**kw)
                            calls.append(
                                {
                                    "seconds": time.perf_counter() - start,
                                    "response": response.model_dump()
                                    if hasattr(response, "model_dump")
                                    else response,
                                }
                            )
                            return response
                        except Exception as exc:
                            calls.append(
                                {
                                    "error": type(exc).__name__,
                                    "http_status": getattr(exc, "status_code", None),
                                    "detail": str(exc)[:2048],
                                }
                            )
                            raise

                def collect(*_):
                    return deepcopy(case["sources"]), {}

                state = dict(
                    assessment_id="engineering-trial",
                    control_id=case["control_id"],
                    objective=(
                        "Evaluate the supplied research rubric and cite evidence; "
                        "do not infer missing facts."
                    ),
                    source_mode="user_evidence_only",
                    react_enabled=True,
                    collected_evidences=[],
                    audit_trail=[],
                )
                state["collected_evidences"] = deepcopy(case.get("initial_sources", []))
                if source_index:
                    state["stored_source_counts"] = {
                        tool: sum(react_collection.source_tool(s) == tool for s in case["sources"])
                        for tool in react_collection.TOOLS
                    }
                started = time.perf_counter()
                error = None
                result = {}
                with (
                    # Only the research packet clock is frozen. Do not mock elapsed time.
                    patch.object(control_matrix, "evaluate", evaluate_at_snapshot),
                    patch.object(graph_builder, "node_verify", record_verify),
                    patch.object(database, "collect_user_evidence", collect),
                    patch.object(react_collection.ollama, "Client", Recorder),
                ):
                    try:
                        if method == "react":
                            result = graph_builder.build_iso_agent_graph().invoke(state)
                            reads = [
                                s["evidence_id"] for s in result.get("collected_evidences", [])
                            ]
                        else:
                            # All permitted buckets, same complete records, no weaker baseline.
                            state["collected_evidences"] = deepcopy(case["sources"])
                            reads = [s["evidence_id"] for s in case["sources"]]
                            state["audit_trail"] = ["FIXED READ ALL THREE PERMITTED BUCKETS"]
                            result = graph_builder.node_report(
                                graph_builder.node_verify(graph_builder.node_evaluate(state))
                            )
                    except Exception as exc:
                        error = type(exc).__name__ + ": " + str(exc)
                rows.append(
                    dict(
                        case_id=case["case_id"],
                        control_id=case["control_id"],
                        repeat=repeat,
                        method=method,
                        expected=case["expected"],
                        actual=result.get("compliance_status"),
                        error=error,
                        seconds=time.perf_counter() - started,
                        read_ids=reads,
                        unread_ids=[s["evidence_id"] for s in case["sources"]
                                    if s["evidence_id"] not in reads],
                        verifications=checks,
                        unrelated_read="irrelevant" in reads,
                        tool_calls=len(result.get("react_observations", []))
                        if method == "react"
                        else 3,
                        model_calls=len(calls),
                        model_responses=calls,
                        trace=result.get("audit_trail", []),
                        citations=result.get("validated_evidence_ids", []),
                    )
                )
                (output / "results.json").write_text(
                    json.dumps(rows, ensure_ascii=False, indent=2, default=str), encoding="utf8"
                )
    summary = {}
    for method in ("linear", "react"):
        group = [r for r in rows if r["method"] == method]
        times = [r["seconds"] for r in group]
        summary[method] = dict(
            total=len(group),
            matched=sum(r["actual"] == r["expected"] for r in group),
            errors=sum(r["error"] is not None for r in group),
            median_seconds=statistics.median(times),
            min_seconds=min(times),
            max_seconds=max(times),
            model_calls=sum(r["model_calls"] for r in group),
            tool_calls=sum(r["tool_calls"] for r in group),
            sources_read=sum(len(r["read_ids"]) for r in group),
            unrelated_reads=sum(r["unrelated_read"] for r in group),
        )
    report = dict(
        scope=(
            f"{len(frozen)} synthetic supplied-record cases; "
            "repeated measurements are not independent cases. "
            "In-memory read adapter, real Qwen, production graph/evaluator; "
            "no Docker probe latency."
        ),
        model=os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
        snapshot_sha256=sha256(raw).hexdigest(),
        repeats=repeats,
        distinct_cases=len(frozen),
        record_clock=CLOCK.isoformat(),
        source_index_enabled=source_index,
        summary=summary,
    )
    (output / "summary.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--repeats", type=int, choices=(1, 2, 3), default=3)
    p.add_argument("--locked-input", type=Path)
    p.add_argument("--source-index", action="store_true")
    a = p.parse_args()
    run(a.output, a.repeats, a.locked_input, a.source_index)
    summarize(a.output)
