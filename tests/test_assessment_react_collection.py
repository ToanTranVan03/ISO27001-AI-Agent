import pytest

from agent_core import graph_builder, react_collection
from backend import database


@pytest.mark.parametrize(
    ("control", "kind", "second_tool"),
    [
        ("A.8.8", "EVID_TECH_VULN_CONFIG", "read_probe_receipts"),
        ("A.8.5", "EVID_TECH_MFA_CONFIG", "read_configuration"),
    ],
)
def test_graph_revisits_collection_after_empty_observation(monkeypatch, control, kind, second_tool):
    source = {"evidence_id": "E1", "evidence_type": kind, "content": "fixture"}
    scopes = []

    def collect(cid, assessment):
        scopes.append((cid, assessment))
        return [source], {}

    def choose(state, remaining, timeout):
        observed = state["react_observations"]
        assert timeout > 0
        if len(observed) == 1:
            assert observed[0]["status"] == "no_new_sources"
        choice = ["read_inventory", second_tool, "finish"][len(observed)]
        return react_collection.Decision(tool=choice, reason="fixture decision")

    def evaluate(state):
        assert state["collected_evidences"] == [source]
        return dict(state, compliance_status="Partially Compliant", confidence=0.8,
                    rationale="Fixture", proposed_evidence_ids=["E1"])

    monkeypatch.setattr(database, "collect_user_evidence", collect)
    monkeypatch.setattr(react_collection, "select_tool", choose)
    monkeypatch.setattr(graph_builder, "node_evaluate", evaluate)
    result = run(control)
    assert scopes == [(control, "isolated-test")] * 2
    assert result["validated_evidence_ids"] == ["E1"]
    assert result["audit_trail"][-1] == "REPORT"


def run(control):
    return graph_builder.build_iso_agent_graph().invoke({
        "assessment_id": "isolated-test", "control_id": control,
        "objective": "Kiểm tra theo rubric", "source_mode": "user_evidence_only",
        "react_enabled": True, "collected_evidences": [], "audit_trail": [],
    })


def test_exhaustion_keeps_missing_evidence(monkeypatch):
    monkeypatch.setattr(database, "collect_user_evidence", lambda *_: ([], {}))
    monkeypatch.setattr(react_collection, "select_tool", lambda _, remaining, __:
                        react_collection.Decision(tool=remaining[0], reason="collect"))
    result = run("A.8.8")
    assert result["compliance_status"] == "Insufficient Evidence"
    assert len(result["react_observations"]) == react_collection.MAX_STEPS
    assert "REACT STOP: tool_limit" in result["audit_trail"]


def test_unregistered_tool_never_reaches_collector(monkeypatch):
    def forbidden(*_):
        pytest.fail("Unexpected evidence read")

    monkeypatch.setattr(database, "collect_user_evidence", forbidden)
    monkeypatch.setattr(react_collection, "select_tool", lambda *_:
                        react_collection.Decision(tool="unregistered", reason="invalid"))
    result = run("A.8.8")
    assert result["react_observations"] == []
    assert result["compliance_status"] == "Insufficient Evidence"
    assert any("unregistered_or_repeated_tool" in row for row in result["audit_trail"])


def test_graph_stops_when_first_tool_supplies_evidence(monkeypatch):
    source = {"evidence_id": "E1", "evidence_type": "EVID_TECH_VULN_CONFIG", "content": "fixture"}
    monkeypatch.setattr(database, "collect_user_evidence", lambda *_: ([source], {}))
    choices = iter(["read_probe_receipts", "finish"])
    monkeypatch.setattr(react_collection, "select_tool", lambda *_:
                        react_collection.Decision(tool=next(choices), reason="fixture decision"))
    monkeypatch.setattr(graph_builder, "node_evaluate", lambda state: dict(
        state, compliance_status="Partially Compliant", confidence=0.8,
        rationale="Fixture", proposed_evidence_ids=["E1"],
    ))
    result = run("A.8.8")
    assert len(result["react_observations"]) == 1
    assert result["validated_evidence_ids"] == ["E1"]


@pytest.mark.parametrize("has_configuration", [True, False])
def test_verification_can_request_another_read_once(monkeypatch, has_configuration):
    receipt = {"evidence_id": "E1", "evidence_type": "PROBE", "content": "fixture"}
    configuration = {"evidence_id": "E2", "evidence_type": "CONFIG", "content": "fixture"}
    sources = [receipt, configuration] if has_configuration else [receipt]
    monkeypatch.setattr(database, "collect_user_evidence", lambda *_: (sources, {}))
    choices = iter(["read_probe_receipts", "finish", "read_configuration", "finish"])
    evaluations = []

    def choose(state, remaining, _timeout):
        choice = next(choices)
        if choice == "read_configuration":
            assert state["react_feedback"] == "Thiếu cấu hình."
            assert choice in remaining and "read_probe_receipts" not in remaining
        return react_collection.Decision(tool=choice, reason="fixture decision")

    def evaluate(state):
        ids = [evidence["evidence_id"] for evidence in state["collected_evidences"]]
        evaluations.append(ids)
        complete = "E2" in ids
        return dict(
            state, compliance_status="Compliant" if complete else "Insufficient Evidence",
            confidence=1.0 if complete else 0.0, rationale="Đủ nguồn." if complete
            else "Thiếu cấu hình.", proposed_evidence_ids=ids,
        )

    monkeypatch.setattr(react_collection, "select_tool", choose)
    monkeypatch.setattr(graph_builder, "node_evaluate", evaluate)
    result = run("A.8.5")
    assert evaluations == ([["E1"], ["E1", "E2"]] if has_configuration else [["E1"]])
    assert result["compliance_status"] == (
        "Compliant" if has_configuration else "Insufficient Evidence"
    )
    assert result["audit_trail"].count("REACT RESUME: verified evidence is insufficient") == 1
    assert result["audit_trail"][-1] == "REPORT"
