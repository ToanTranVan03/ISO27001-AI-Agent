"""Read existing reports and timestamp-scoped local Ollama receipts; never run a model."""

import argparse
import json
from datetime import datetime
from hashlib import sha256
from pathlib import Path


def audit(root):
    root = Path(root)
    summary = json.loads(
        (root / "docs/native-source-summary-1212.json").read_text(encoding="utf-8")
    )
    reports = {}
    for path in (root / "work").glob("*/*report.json"):
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(report, dict) and report.get("job_id"):
                reports.setdefault(report["job_id"], (path, report))
        except (ValueError, OSError):
            continue
    rows = []
    for item in summary["controls"]:
        found = reports.get(item["job_id"])
        if not found:
            rows.append(
                dict(
                    control_id=item["control_id"], job_id=item["job_id"], status="MISSING_ARTIFACT"
                )
            )
            continue
        path, report = found
        start = datetime.fromisoformat(report["started_at"])
        end = datetime.fromisoformat(report["finished_at"])
        events = []
        for log in path.parent.glob("*ollama.jsonl"):
            for line in log.read_text(encoding="utf-8").splitlines():
                event = json.loads(line)
                if (
                    event.get("control_id") == item["control_id"]
                    and start <= datetime.fromisoformat(event["recorded_at"]) <= end
                ):
                    events.append(event)
        # Downloads copied out of the retained DB directory still reference that DB's log.
        if not events:
            for log in (root / "work").glob("iso_acceptance_*/*ollama.jsonl"):
                for line in log.read_text(encoding="utf-8").splitlines():
                    event = json.loads(line)
                    if (
                        event.get("control_id") == item["control_id"]
                        and start <= datetime.fromisoformat(event["recorded_at"]) <= end
                    ):
                        events.append(event)
        trace = report.get("audit_trail", [])
        observations = []
        decisions = []
        for entry in trace:
            if entry.startswith("REACT OBSERVE "):
                observations.append(json.loads(entry.removeprefix("REACT OBSERVE ")))
            if entry.startswith("REACT DECISION "):
                decisions.append(json.loads(entry.removeprefix("REACT DECISION ")))
        failures = [
            d
            for d in decisions
            if d.get("outcome") in ("invalid_payload", "provider_error", "rejected")
        ]
        recovered = [
            d["step"]
            for d in failures
            if any(
                n.get("step") == d.get("step")
                and n.get("attempt", 0) > d.get("attempt", 0)
                and n.get("outcome") == "selected"
                for n in decisions
            )
        ]
        actual_hash = sha256(
            json.dumps(report, sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest()
        valid = bool(
            report["control_id"] == item["control_id"]
            and report["assessment_id"] == item["assessment_id"]
            and events
            and all(
                e.get("request_sha256")
                and e.get("response_sha256")
                and e.get("requested_model") == "qwen2.5:7b"
                and (e.get("status_code") != 200 or e.get("returned_model") == "qwen2.5:7b")
                for e in events
            )
            and actual_hash == item["report_payload_sha256_canonical"]
        )
        rows.append(
            dict(
                control_id=item["control_id"],
                job_id=item["job_id"],
                assessment_id=report["assessment_id"],
                url=item["url"],
                report=str(path.relative_to(root)),
                report_hash_match=actual_hash == item["report_payload_sha256_canonical"],
                execution_mode=report.get("execution_mode"),
                elapsed_seconds=(end - start).total_seconds(),
                model_calls=len(events),
                http200=sum(e.get("status_code") == 200 for e in events),
                tools=[o.get("tool") for o in observations],
                model_errors=failures,
                recovered_steps=recovered,
                source_ids=report.get("evidence_ids", []),
                verify_resume_events=[e for e in trace if e.startswith("REACT RESUME ")],
                conclusion=report.get("conclusion"),
                status="PROVEN_MODEL_CALLS" if valid else "INSUFFICIENT_TELEMETRY",
                limitation=(
                    "Model selects tools; native rules always grade fields, not an LLM failure "
                    "fallback. Retries remain degraded. No expert labels or HTTP200 "
                    "accuracy inference"
                ),
            )
        )
    return dict(
        scope="Existing selected runs, not population accuracy or complete website acceptance",
        controls=rows,
        proven=sum(r["status"] == "PROVEN_MODEL_CALLS" for r in rows),
        missing=sum(r["status"] != "PROVEN_MODEL_CALLS" for r in rows),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", required=True)
    a = p.parse_args()
    root = Path(__file__).resolve().parents[1]
    result = audit(root)
    Path(a.output).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"proven": result["proven"], "missing": result["missing"]}))
