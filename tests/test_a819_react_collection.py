import json

import pytest

from agent_core import graph_builder, react_collection
from backend import database
from evidence_collectors import a819_live_reads as lab


@pytest.mark.parametrize(
    ("observed", "model_status", "marker"),
    [
        ("12.4+deb12u15", "Compliant", "A819 PACKAGE CRITERION Compliant"),
        ("12.4+deb12u16", "Non-Compliant", "A819 PACKAGE CRITERION Non-Compliant"),
        ("12.4+deb12u16", "Compliant", "A819 RUBRIC BLOCK: expected Non-Compliant"),
        (None, None, "EVALUATE A819 MISSING POLICY OR LIVE INVENTORY"),
    ],
)
def test_graph_keeps_package_result_separate_from_control(monkeypatch, observed, model_status, marker):
    monkeypatch.setenv("ISO_A819_REACT_LIVE_READS", "1")
    policy = {
        "evidence_id": "WEB-policy", "evidence_type": "EVID_DOC_POLICY",
        "sha256_hash": lab.POLICY_SHA256, "source": "upload-source://A.8.19/policy.json",
        "content": json.dumps({"content": json.dumps(lab.POLICY)}),
    }
    measurement = {"evidence_id": "LIVE-A819-test", "content": json.dumps({"installed_version": observed})}
    monkeypatch.setattr(database, "collect_user_evidence", lambda *_: ([policy] if observed else [], {}))
    monkeypatch.setattr(react_collection, "select_tool", lambda _, tools, __:
                        react_collection.Decision(tool=tools[0], reason="fixture decision"))

    def collect(*_):
        assert observed is not None
        return measurement

    class Client:
        def __init__(self, **_):
            assert model_status is not None

        def chat(self, **_):
            return {"message": {"content": json.dumps({
                "status": model_status, "confidence": 0.9, "rationale": "Fixture",
                "evidence_ids": [policy["evidence_id"], measurement["evidence_id"]],
            })}}

    monkeypatch.setattr(lab, "collect", collect)
    monkeypatch.setattr(graph_builder.ollama, "Client", Client)
    result = graph_builder.build_iso_agent_graph().invoke({
        "assessment_id": lab.ASSESSMENT, "control_id": "A.8.19", "control_name": "A.8.19",
        "objective": "Kiểm tra gói", "source_mode": "user_evidence_only",
        "react_enabled": True, "collected_evidences": [], "audit_trail": [],
    })
    assert result["compliance_status"] == "Insufficient Evidence"
    assert marker in result["audit_trail"]
    assert result["validated_evidence_ids"] == (
        ["WEB-policy", "LIVE-A819-test"] if marker.startswith("A819 PACKAGE") else []
    )


def test_scope_and_wrong_asset_cannot_execute_package_read(monkeypatch):
    monkeypatch.setenv("ISO_A819_REACT_LIVE_READS", "1")
    commands = []

    def docker_read(args, _):
        commands.append(args[0])
        return "wrong-asset"

    monkeypatch.setattr(lab.a88_live_reads, "docker_read", docker_read)
    with pytest.raises(ValueError, match="scope"):
        lab.collect("other-assessment", "A.8.19", 4)
    assert commands == []
    with pytest.raises(ValueError, match="identity"):
        lab.collect(lab.ASSESSMENT, "A.8.19", 4)
    assert commands == ["inspect"]
