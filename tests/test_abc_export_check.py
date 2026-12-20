import json

import pytest

from backend.assessment_export import pdf, xlsx
from scripts.check_abc_exports import check


def test_generic_missing_evidence_export_checks_identity_and_conclusion(tmp_path):
    report = dict(
        job_id="generic-trial",
        assessment_id="isolated",
        control_id="A.8.15",
        conclusion="Insufficient Evidence",
        audit_trail=["VERIFY"],
    )
    path = tmp_path / "report.json"
    path.write_text(json.dumps(report), encoding="utf-8")
    path.with_suffix(".pdf").write_bytes(pdf(report))
    path.with_suffix(".xlsx").write_bytes(xlsx(report))
    assert check(path)["subjects"] is None
    report["job_id"] = "another-trial"
    path.write_text(json.dumps(report), encoding="utf-8")
    with pytest.raises(AssertionError):
        check(path)
