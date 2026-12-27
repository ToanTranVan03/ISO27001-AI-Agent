import json
from time import monotonic

import pytest

from agent_core import react_collection as react
from scripts.recovery_trial import freeze, submissions


def test_partial_read_goes_to_verify_before_retry(monkeypatch):
    state = dict(
        control_id="A.8.13",
        assessment_id="demo",
        audit_trail=[],
        react_observations=[dict(tool="read_probe_receipts", status="new_sources")],
        collected_evidences=[dict(evidence_id="E", evidence_type="PROBE")],
        stored_source_counts=dict(read_probe_receipts=2, read_inventory=0, read_configuration=0),
        react_deadline=monotonic() + 10,
    )
    monkeypatch.setattr(react, "select_tool", lambda *a, **kw: pytest.fail("Premature retry"))
    assert react.react_decide(state)["react_finished"]
    state["rationale"] = "Missing file"
    assert react.reconsider_evidence(state)["react_feedback"]
    monkeypatch.setattr(
        react,
        "select_tool",
        lambda *a, **kw: react.Decision(tool="read_probe_receipts", reason="retry"),
    )
    assert react.react_decide(state)["react_tool"] == "read_probe_receipts"


def test_external_submission_keeps_reference_out_of_sources(tmp_path):
    raw = "Example data for recovery test. A short archive, version 42."
    packet = tmp_path / "source.json"
    row = dict(copy=raw, restore=raw, delivery="late", expected="Compliant")
    packet.write_text(json.dumps([row]))
    freeze(tmp_path / "trial", packet)
    manifest = json.loads((tmp_path / "trial/locked.json").read_bytes())
    assert manifest["submission_sha256"] == submissions(packet)[1]
    assert "Compliant" not in json.dumps(manifest["cases"][0]["sources"])
    packet.write_text(json.dumps([dict(row, tool="read_inventory")]))
    with pytest.raises(ValueError):
        submissions(packet)
