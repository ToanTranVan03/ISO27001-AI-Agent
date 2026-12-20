import json

from scripts.build_abc_acceptance_handover import build


def test_handover_preserves_attempts_and_does_not_claim_unobserved_controls(tmp_path):
    roots = []
    for i, conclusion in enumerate(("Insufficient Evidence", "Compliant")):
        folder = tmp_path / str(i)
        folder.mkdir()
        report = dict(
            job_id=str(i), control_id="A.8.15", conclusion=conclusion, audit_trail=["VERIFY"]
        )
        (folder / "abc-A.8.15-report.json").write_text(json.dumps(report), encoding="utf-8")
        row = dict(
            control_id="A.8.15",
            job_id=str(i),
            actual=conclusion,
            expected="Compliant",
            matched=i == 1,
            subjects=0,
        )
        (folder / "record-matrix-56.json").write_text(
            json.dumps({"results": [row]}), encoding="utf-8"
        )
        roots.append(folder)
    output = tmp_path / "handover"
    result = build(roots, output)
    assert result["controls_observed"] == 1
    assert result["attempts"] == 2
    assert result["expert_labels"] == 0
    assert result["checklist_pass"] == 11
    data = json.loads((output / "ket-qua.json").read_text(encoding="utf-8"))
    assert data["results"][0]["job_id"] == "1"
    assert roots[1].resolve().as_uri() in (output / "ABC_Acceptance.html").read_text(
        encoding="utf-8"
    )
