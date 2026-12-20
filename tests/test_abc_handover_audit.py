import hashlib
import json

from scripts.audit_abc_handover import audit, pointer


def test_fixture_audit_counts_nonexclusive_model_and_rule_roles(tmp_path):
    report = dict(
        control_id="A.8.28",
        job_id="unit-fixture",
        conclusion="Compliant",
        started_at="2026-12-20T00:00:00+00:00",
        finished_at="2026-12-20T00:00:02+00:00",
        audit_trail=["EVALUATE TECHNICAL SOURCE JOIN; NO LLM CLASSIFICATION"],
        control_record_report={"subjects": [{"evidence": [], "criterion_results": []}]},
    )
    raw = json.dumps(report).encode()
    path = tmp_path / "abc-A.8.28-report.json"
    path.write_bytes(raw)
    (tmp_path / "abc-A.8.28-download.json").write_bytes(raw)
    event = dict(
        control_id="A.8.28",
        recorded_at="2026-12-20T00:00:01+00:00",
        status_code=200,
        requested_model="qwen2.5:7b",
        returned_model="qwen2.5:7b",
        response={"fixture": True},
    )
    wrong = dict(event, control_id="another-control")
    late = dict(event, recorded_at="2026-12-20T00:00:03+00:00")
    (tmp_path / "record-matrix-ollama.jsonl").write_text(
        "\n".join(json.dumps(e) for e in [event, wrong, late]), encoding="utf-8"
    )
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "results": [
                    {"report_file": str(path), "report_sha256": hashlib.sha256(raw).hexdigest()}
                ]
            }
        ),
        encoding="utf-8",
    )
    result = audit(manifest)
    assert result["controls"] == result["qwen_selection_controls"] == 1
    assert result["rule_classification_controls"] == result["edge_controls"] == 1
    assert result["rows"][0]["qwen_http_200"] == 1
    assert result["structure_only_controls"] == result["qwen_classification_controls"] == 0


def test_pointer_unescapes_original_json_field_names():
    assert pointer({"a/b": [{"~value": "high"}]}, "/a~1b/0/~0value") == "high"
