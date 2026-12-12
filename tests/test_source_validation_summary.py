import json

import pytest

from scripts import summarize_source_validation as subject


def test_failed_trial_cannot_enter_success_metrics(tmp_path):
    receipt = tmp_path / "failed.json"
    receipt.write_text(json.dumps({"passed": False}))
    with pytest.raises(ValueError, match="successful isolated"):
        subject.summarize([receipt])


def test_join_rejects_report_of_a_different_assessment(tmp_path, monkeypatch):
    monkeypatch.setattr(subject, "ROOT", tmp_path)
    folder = tmp_path / "work" / "isolated"
    folder.mkdir(parents=True)
    receipt = tmp_path / "receipt.json"
    receipt.write_text(
        json.dumps(
            {
                "passed": True,
                "main_table_counts_unchanged": True,
                "database": "isolated",
                "code_state": {},
                "retained_record_matrix": {"port": 8000},
            }
        )
    )
    (folder / "record-matrix-56.json").write_text(
        json.dumps(
            {
                "results": [
                    {
                        "job_id": "job-1",
                        "assessment_id": "expected-assessment",
                        "control_id": "A.6.3",
                        "actual": "Compliant",
                    }
                ]
            }
        )
    )
    (folder / "case-report.json").write_text(
        json.dumps(
            {
                "job_id": "job-1",
                "assessment_id": "different-assessment",
                "control_id": "A.6.3",
                "conclusion": "Compliant",
            }
        )
    )
    (folder / "record-matrix-ollama.jsonl").write_text("")
    with pytest.raises(ValueError, match="Proof and original report differ"):
        subject.summarize([receipt])
