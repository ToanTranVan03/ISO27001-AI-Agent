"""Summarize existing isolated trials without calling a model or exposing credentials."""

import argparse
import json
from datetime import datetime
from hashlib import sha256
from pathlib import Path

from scripts.source_validation_metrics import metrics

ROOT = Path(__file__).resolve().parents[1]


def summarize(receipts: list[Path]) -> dict:
    rows, runs = [], []
    for receipt_path in receipts:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        if not receipt.get("passed") or not receipt.get("main_table_counts_unchanged"):
            raise ValueError("Use successful isolated receipts with unchanged main data")
        folder = ROOT / "work" / receipt["database"]
        proof = json.loads((folder / "record-matrix-56.json").read_text(encoding="utf-8"))
        reports = {}
        for path in folder.glob("*report.json"):
            report = json.loads(path.read_text(encoding="utf-8"))
            reports[report["job_id"]] = (path, report)
        events = [
            json.loads(line)
            for line in (folder / "record-matrix-ollama.jsonl")
            .read_text(encoding="utf-8")
            .splitlines()
        ]
        runs.append(
            {
                "receipt": str(receipt_path.relative_to(ROOT)),
                "sha256": sha256(receipt_path.read_bytes()).hexdigest(),
                "code_state": receipt["code_state"],
            }
        )
        port = receipt["retained_record_matrix"]["port"]
        for item in proof["results"]:
            path, report = reports[item["job_id"]]
            if (
                report["assessment_id"] != item["assessment_id"]
                or report["control_id"] != item["control_id"]
                or report["conclusion"] != item["actual"]
            ):
                raise ValueError("Proof and original report differ")
            start, end = (datetime.fromisoformat(report[k]) for k in ("started_at", "finished_at"))
            calls = [
                e
                for e in events
                if e["control_id"] == item["control_id"]
                and start <= datetime.fromisoformat(e["recorded_at"]) <= end
            ]
            trace = report.get("audit_trail", [])
            decisions = [
                json.loads(t.removeprefix("REACT DECISION "))
                for t in trace
                if t.startswith("REACT DECISION ")
            ]
            resumes = [
                json.loads(t.removeprefix("REACT RESUME "))
                for t in trace
                if t.startswith("REACT RESUME ")
            ]
            rows.append(
                {
                    **item,
                    "url": f"http://127.0.0.1:{port}" + item["route"],
                    "report": str(path.relative_to(ROOT)),
                    "report_sha256": sha256(path.read_bytes()).hexdigest(),
                    "elapsed_seconds": (end - start).total_seconds(),
                    "model_calls": len(calls),
                    "http200": sum(e.get("status_code") == 200 for e in calls),
                    "returned_models": sorted({e.get("returned_model", "unknown") for e in calls}),
                    "tool_selections": sum(d.get("outcome") == "selected" for d in decisions),
                    "tool_observations": sum(t.startswith("REACT OBSERVE ") for t in trace),
                    "selection_errors": sum(
                        d.get("outcome") in ("invalid_payload", "provider_error", "rejected")
                        for d in decisions
                    ),
                    "verify_resume_started": sum(e.get("event") == "started" for e in resumes),
                }
            )
    groups = {}
    for family in ("A.6", "A.7", "A.8"):
        selected = [r for r in rows if r["control_id"].startswith(family + ".")]
        groups[family] = {
            **metrics(selected),
            "controls": sorted({r["control_id"] for r in selected}),
            "elapsed_seconds_sum": sum(r["elapsed_seconds"] for r in selected),
            "model_calls": sum(r["model_calls"] for r in selected),
            "tool_selections": sum(r["tool_selections"] for r in selected),
            "verify_resume_started": sum(r["verify_resume_started"] for r in selected),
            "degraded": sum(r["execution_mode"] != "REACT_TRACE" for r in selected),
            "automatic_tool_fallback": 0,
        }
    return {
        "scope": "Frozen synthetic record labels on selected controls; not experts or full ISO",
        "latency_limit": "Observed elapsed time only; not a controlled performance comparison",
        "overall": metrics(rows),
        "groups": groups,
        "runs": runs,
        "results": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", action="append", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = summarize([p.resolve() for p in args.receipt])
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        json.dumps({"total": result["overall"]["total"], "matched": result["overall"]["matched"]})
    )
