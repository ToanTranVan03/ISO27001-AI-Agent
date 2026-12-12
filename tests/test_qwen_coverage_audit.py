import json
from hashlib import sha256

from scripts.audit_qwen_control_coverage import audit


def setup(root, returned="qwen2.5:7b", include=True):
    (root / "docs").mkdir()
    folder = root / "work" / "iso_acceptance_test"
    folder.mkdir(parents=True)
    report = dict(
        job_id="run-1",
        assessment_id="trial-1",
        control_id="A.6.3",
        started_at="2026-12-12T00:00:00+00:00",
        finished_at="2026-12-12T00:00:10+00:00",
        audit_trail=[],
        conclusion="Insufficient Evidence",
        execution_mode="REACT_TRACE",
    )
    (folder / "case-report.json").write_text(json.dumps(report))
    (root / "docs/native-source-summary-1212.json").write_text(
        json.dumps(
            dict(
                controls=[
                    dict(
                        job_id="run-1",
                        assessment_id="trial-1",
                        control_id="A.6.3",
                        url="http://127.0.0.1:8000",
                        report_payload_sha256_canonical=sha256(
                            json.dumps(report, sort_keys=True, ensure_ascii=False).encode()
                        ).hexdigest(),
                    )
                ]
            )
        )
    )
    if include:
        (folder / "record-matrix-ollama.jsonl").write_text(
            json.dumps(
                dict(
                    recorded_at="2026-12-12T00:00:05+00:00",
                    control_id="A.6.3",
                    requested_model="qwen2.5:7b",
                    returned_model=returned,
                    status_code=200,
                    request_sha256="a" * 64,
                    response_sha256="b" * 64,
                )
            )
            + "\n"
        )


def test_http200_wrong_model_does_not_prove_requested_model(tmp_path):
    setup(tmp_path, returned="different-model")
    assert audit(tmp_path)["missing"] == 1


def test_missing_receipt_is_not_fabricated_from_a_trace(tmp_path):
    setup(tmp_path, include=False)
    assert audit(tmp_path)["proven"] == 0


def test_matching_run_hash_and_model_receipt_are_counted(tmp_path):
    setup(tmp_path)
    assert audit(tmp_path)["proven"] == 1
