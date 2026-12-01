import hashlib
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
    from agent_core import a88_criteria, graph_builder

    source_id = "LIVE-A88-fixture"
    tool = "live_package_versions"
    content = json.dumps({"assessment_id": lab.ASSESSMENT, "asset_id": lab.ASSET,
                          "tool": tool, "observed_at": "2026-11-29T13:00:00Z"})
    result = {"criteria": [
        {"criterion_id": a88_criteria.SCAN, "conclusion": a88_criteria.MISSING, "evidence_ids": []},
        {"criterion_id": a88_criteria.PATCH, "conclusion": a88_criteria.PASS, "evidence_ids": [source_id]},
    ]}

    class Client:
        def __init__(self, **_):
            pass

        def chat(self, **_):
            return {"message": {"content": json.dumps(result)}}

    monkeypatch.setattr(graph_builder.ollama, "Client", Client)
    monkeypatch.delenv("ISO_A88_REACT_LIVE_READS", raising=False)
    monkeypatch.delenv("ISO_A88_CRITERIA_VM_ASSET_ID", raising=False)
    state = graph_builder.node_evaluate({
        "assessment_id": lab.ASSESSMENT, "control_id": "A.8.8", "control_name": "A.8.8",
        "react_enabled": True, "source_mode": "user_evidence_only", "audit_trail": [],
        "collected_evidences": [{"evidence_id": source_id, "content": content,
                                 "source": f"a8-capture://{lab.ASSET}/{tool}",
                                 "sha256_hash": hashlib.sha256(content.encode()).hexdigest()}],
    })
    assert state["compliance_status"] == "Insufficient Evidence"
    assert "seven-day" not in state["rationale"]
    assert state["criterion_report"]["criteria"][1]["block_reason"] == "criterion_rubric_mismatch"
