import json
import subprocess

import pytest

from agent_core.model_input import project_a88_inventory
from evidence_collectors import a88_live_reads as lab


def test_scope_mismatch_never_calls_docker(monkeypatch):
    monkeypatch.setenv("ISO_A88_REACT_LIVE_READS", "1")
    monkeypatch.setattr(lab, "docker_read", lambda *_: pytest.fail("Unexpected Docker call"))
    with pytest.raises(ValueError, match="outside"):
        lab.collect("live_package_versions", "other-assessment", "A.8.8", 4)


def test_wrong_asset_never_executes_probe(monkeypatch):
    monkeypatch.setenv("ISO_A88_REACT_LIVE_READS", "1")

    def inspect(args, _):
        assert args[0] == "inspect"
        return "wrong-asset"

    monkeypatch.setattr(lab, "docker_read", inspect)
    with pytest.raises(ValueError, match="identity"):
        lab.collect("live_os_configuration", lab.ASSESSMENT, "A.8.8", 4)


def test_live_tool_error_is_recorded_without_creating_evidence(monkeypatch):
    from agent_core.react_collection import react_observe

    monkeypatch.setenv("ISO_A88_REACT_LIVE_READS", "1")

    def broken(*_):
        raise subprocess.CalledProcessError(1, "docker")

    monkeypatch.setattr(lab, "docker_read", broken)
    state = {
        "assessment_id": lab.ASSESSMENT, "control_id": "A.8.8",
        "source_mode": "user_evidence_only", "react_tool": "live_package_versions",
        "react_deadline": float("inf"), "react_observations": [],
        "collected_evidences": [], "audit_trail": [],
    }
    result = react_observe(state)
    assert result["collected_evidences"] == []
    assert result["react_observations"][0]["status"] == "tool_error"


def test_projection_preserves_source_hash_and_points_to_omitted_rows():
    payload = {
        "kind": "CONTAINER_INVENTORY_SYNTHETIC_ADVISORY",
        "raw_probe": {
            "asset_id": "lab", "observed_at": "2026-11-29T13:00:00Z",
            "observations": {"inventory": "dpkg\t1.21\n" * 2000, "inventory_rc": 0},
        },
    }
    source = {"evidence_id": "E1", "sha256_hash": "original",
              "content": json.dumps({"content": json.dumps(payload)})}
    projected, omissions = project_a88_inventory([source])
    assert projected[0]["sha256_hash"] == "original"
    assert json.loads(projected[0]["content"])["package_rows"] == 2000
    assert omissions[0]["locator"] == "$.raw_probe.observations.inventory"
    assert len(projected[0]["content"]) < 500


def test_representative_lab_cannot_establish_full_control(monkeypatch):
    from agent_core import graph_builder

    source_id = "WEB-2c408716b50408e37e611a04b666634a"
    result = {
        "status": "Partially Compliant", "confidence": 0.8,
        "rationale": "Unsupported claim about a seven-day delay", "evidence_ids": [source_id],
    }

    class Client:
        def __init__(self, **_):
            pass

        def chat(self, **_):
            return {"message": {"content": json.dumps(result)}}

    monkeypatch.setattr(graph_builder.ollama, "Client", Client)
    monkeypatch.setattr(graph_builder, "get_rubric", lambda _: None)
    state = graph_builder.node_evaluate({
        "assessment_id": lab.ASSESSMENT, "control_id": "A.8.8", "control_name": "A.8.8",
        "react_enabled": True, "source_mode": "user_evidence_only", "audit_trail": [],
        "collected_evidences": [{"evidence_id": source_id, "content": "Lab receipt"}],
    })
    assert state["compliance_status"] == "Insufficient Evidence"
    assert "seven-day" not in state["rationale"]
    assert "REACT REPRESENTATIVE RUBRIC MODEL STATUS: Partially Compliant" in state["audit_trail"]
