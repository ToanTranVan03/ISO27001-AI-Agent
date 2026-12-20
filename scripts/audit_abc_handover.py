"""Read preserved ABC reports; never execute a model, oracle, or database write."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import mean, median


def instant(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def pointer(document, path):
    for part in path.split("/")[1:]:
        part = part.replace("~1", "/").replace("~0", "~")
        document = document[int(part)] if isinstance(document, list) else document[part]
    return document


def audit(manifest: Path) -> dict:
    data = json.loads(manifest.read_text(encoding="utf-8"))
    rows = []
    checked_fields = 0
    field_errors = []
    other_fields = 0
    for entry in data["results"]:
        path = Path(entry["report_file"])
        report = json.loads(path.read_text(encoding="utf-8"))
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["report_sha256"]
        root = path.parent
        logs = root / "record-matrix-ollama.jsonl"
        events = [json.loads(line) for line in logs.read_text(encoding="utf-8").splitlines()]
        calls = [
            e
            for e in events
            if e.get("control_id") == report["control_id"]
            and instant(report["started_at"])
            <= instant(e["recorded_at"])
            <= instant(report["finished_at"])
        ]
        confirmed = [
            e
            for e in calls
            if e.get("status_code") == 200
            and e.get("requested_model") == e.get("returned_model") == "qwen2.5:7b"
            and isinstance(e.get("response"), dict)
        ]
        trail = report["audit_trail"]
        verify_at = next((i for i, event in enumerate(trail) if event == "VERIFY"), len(trail))
        reads = [event for event in trail if event.startswith("REACT OBSERVE ")]
        after_verify = [
            event for event in trail[verify_at + 1 :] if event.startswith("REACT OBSERVE ")
        ]
        detail = report.get("control_record_report") or {}
        rule = any(
            e.startswith("EVALUATE ") and "SOURCE JOIN; NO LLM CLASSIFICATION" in e for e in trail
        )
        downloaded = json.loads(
            (root / f"abc-{report['control_id']}-download.json").read_text(encoding="utf-8")
        )
        assert downloaded["job_id"] == report["job_id"]
        assert downloaded["conclusion"] == report["conclusion"]
        bindings = {
            ref["evidence_id"]: ref
            for subject in detail.get("subjects", [])
            for ref in subject.get("evidence", [])
            if ref.get("file")
        }
        for subject in detail.get("subjects", []):
            for result in subject.get("criterion_results", []):
                for field in result.get("source_fields", []):
                    ref = bindings.get(field.get("evidence_id"), {})
                    if (
                        not str(ref.get("file", "")).endswith(".json")
                        or "json_pointer" not in field
                    ):
                        other_fields += 1
                        continue
                    original = Path(entry["folder"]) / ref["file"]
                    try:
                        raw = original.read_bytes()
                        assert hashlib.sha256(raw).hexdigest() == ref["original_sha256"]
                        value = pointer(json.loads(raw), field["json_pointer"])
                        encoded = json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
                        assert hashlib.sha256(encoded).hexdigest() == field["value_sha256"]
                        checked_fields += 1
                    except (
                        OSError,
                        KeyError,
                        ValueError,
                        TypeError,
                        IndexError,
                        AssertionError,
                    ) as exc:
                        field_errors.append(
                            dict(
                                control=report["control_id"], field=field, error=type(exc).__name__
                            )
                        )
        rows.append(
            dict(
                control_id=report["control_id"],
                job_id=report["job_id"],
                qwen_http_200=len(confirmed),
                qwen_selection=bool(confirmed),
                rule_classification=rule,
                structure_only=not bool(detail.get("subjects")),
                protocol=detail.get("protocol"),
                edge_download_reload=True,
                needs_authorized_review=True,
                report_file=str(path),
                selection_log=str(logs),
                conclusion=report["conclusion"],
                tool_reads=len(reads),
                after_verify_reads=len(after_verify),
                ui_wall_seconds=entry.get("elapsed_wall_seconds"),
            )
        )
    times = [r["ui_wall_seconds"] for r in rows if r["ui_wall_seconds"] is not None]
    return dict(
        protocol="abc-preserved-evidence-audit-v1",
        controls=len(rows),
        qwen_selection_controls=sum(r["qwen_selection"] for r in rows),
        rule_classification_controls=sum(r["rule_classification"] for r in rows),
        structure_only_controls=sum(r["structure_only"] for r in rows),
        authorized_human_review_controls=len(rows),
        edge_controls=len(rows),
        qwen_classification_controls=0 if all(r["rule_classification"] for r in rows) else None,
        qwen_http_200=sum(r["qwen_http_200"] for r in rows),
        tool_reads=sum(r["tool_reads"] for r in rows),
        controls_read_after_verify=sum(r["after_verify_reads"] > 0 for r in rows),
        after_verify_reads=sum(r["after_verify_reads"] for r in rows),
        mean_ui_wall_seconds=mean(times) if times else None,
        median_ui_wall_seconds=median(times) if times else None,
        time_scope="POST run through exports/screenshots/reload; mixed recorded versions, not LLM-only latency or a paired benchmark",
        protocols=dict(Counter(r["protocol"] for r in rows)),
        json_field_hashes_checked=checked_fields,
        json_field_errors=field_errors,
        non_json_fields_not_checked=other_fields,
        reason_scope="Field/hash traceability only; not expert validation of all reasoning",
        leakage_scope=(
            "Request hashes and responses preserved, not plaintext request bodies; "
            "inspect code/data boundary separately"
        ),
        rows=rows,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.manifest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, ensure_ascii=False))
