import json
import time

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
    monkeypatch.setattr(react_collection, "select_tool", lambda *_, **__:
                        react_collection.Decision(tool="unregistered", reason="invalid"))
    result = run("A.8.8")
    assert result["react_observations"] == []
    assert result["compliance_status"] == "Insufficient Evidence"
    assert any("unregistered_or_repeated_tool" in row for row in result["audit_trail"])
    attempts = [json.loads(row.split(" ", 2)[2]) for row in result["audit_trail"]
                if row.startswith("REACT DECISION ")]
    assert [(row["attempt"], row["outcome"]) for row in attempts] == [
        (1, "rejected"), (2, "rejected"),
    ]


@pytest.mark.parametrize(("first_content", "outcome"), [
    ('{"tool":"read_configuration","reason":"old choice"}', "rejected"),
    ('{"tool":{},"reason":"bad schema"}', "invalid_payload"),
])
def test_live_decision_retries_with_only_remaining_tool(monkeypatch, first_content, outcome):
    lab = react_collection.a88_live_reads
    monkeypatch.setenv("ISO_A88_REACT_LIVE_READS", "1")
    prompts = []

    class Client:
        def __init__(self, **_):
            pass

        def chat(self, *, messages, **_):
            payload = json.loads(messages[1]["content"])
            assert payload["tools"] == ["live_os_configuration"]
            assert list(payload["tool_descriptions"]) == payload["tools"]
            assert "read_configuration" not in messages[0]["content"]
            prompts.append(messages[0]["content"])
            content = first_content if len(prompts) == 1 else (
                '{"tool":"live_os_configuration","reason":"valid choice"}'
            )
            return {"message": {"content": content}}

    monkeypatch.setattr(react_collection.ollama, "Client", Client)
    result = react_collection.react_decide({
        "assessment_id": lab.ASSESSMENT, "control_id": "A.8.8", "objective": "Kiểm tra",
        "collected_evidences": [{"evidence_id": "E1"}], "audit_trail": [],
        "react_observations": [{"tool": "read_probe_receipts", "source_kind": "stored_dossier"},
                               {"tool": "live_package_versions", "source_kind": "live_container"}],
    })
    assert len(prompts) == 2
    assert "Lựa chọn trước bị từ chối" in prompts[1]
    assert result["react_tool"] == "live_os_configuration"
    attempts = [json.loads(row.split(" ", 2)[2]) for row in result["audit_trail"][:-1]]
    assert [(row["step"], row["attempt"], row["outcome"]) for row in attempts] == [
        (3, 1, outcome), (3, 2, "selected"),
    ]
    assert attempts[1]["returned_tool"] == "live_os_configuration"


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


@pytest.mark.parametrize(("case", "expected"), [
    ("new", "new_relevant_sources"),
    ("missing", "no_new_sources"),
    ("duplicate", "duplicate_sources"),
    ("error", "tool_error"),
    ("low_budget", "time_limit"),
    ("noncompliant", None),
    ("evaluation_timeout", "time_limit"),
])
def test_verification_can_request_one_additional_read(monkeypatch, case, expected):
    receipt = {"evidence_id": "E1", "sha256_hash": "hash1", "evidence_type": "PROBE"}
    new = {"evidence_id": "E2", "sha256_hash": "hash1" if case == "duplicate" else "hash2",
           "evidence_type": "CONFIG"}
    collector_calls = []
    evaluations = []
    choices = iter(["read_probe_receipts", "finish", "read_configuration"])

    def collect(control, assessment):
        collector_calls.append((control, assessment))
        if len(collector_calls) == 2 and case == "error":
            raise OSError("fixture")
        return ([receipt] if case == "missing" else [receipt, new]), {}

    def choose(state, remaining, timeout):
        choice = next(choices)
        if choice == "read_configuration":
            assert state["react_feedback"] == "Thiếu cấu hình."
            assert "read_probe_receipts" not in remaining
            assert choice in remaining
            if case == "low_budget":
                state["react_deadline"] = time.monotonic() - 0.001
        assert timeout > 0
        return react_collection.Decision(tool=choice, reason="fixture decision")

    def evaluate(state):
        ids = [source["evidence_id"] for source in state["collected_evidences"]]
        evaluations.append(ids)
        if case == "evaluation_timeout" and ids == ["E1", "E2"]:
            raise TimeoutError
        status = ("Non-Compliant" if case == "noncompliant" else
                  "Compliant" if ids == ["E1", "E2"] else "Insufficient Evidence")
        return dict(state, compliance_status=status, confidence=0.8,
                    rationale="Thiếu cấu hình.", proposed_evidence_ids=ids)

    monkeypatch.setattr(database, "collect_user_evidence", collect)
    monkeypatch.setattr(react_collection, "select_tool", choose)
    monkeypatch.setattr(graph_builder, "node_evaluate", evaluate)
    result = run("A.8.5")
    trail = result["audit_trail"]
    resume = [json.loads(row[len(react_collection.RESUME_TRACE):]) for row in trail
              if row.startswith(react_collection.RESUME_TRACE)]
    assert [row["event"] for row in resume].count("started") == (expected is not None)
    assert [row["reason"] for row in resume][-1:] == ([expected] if expected else [])
    if case in ("new", "evaluation_timeout"):
        assert evaluations == [["E1"], ["E1", "E2"]]
    else:
        assert evaluations == [["E1"]]
    assert result["validated_evidence_ids"] == (["E1", "E2"] if case == "new" else ["E1"])
    assert result["compliance_status"] == (
        "Non-Compliant" if case == "noncompliant" else
        "Compliant" if case == "new" else "Insufficient Evidence"
    )
    assert trail[-1] == "REPORT"
    reads = [row for row in trail if row.startswith("REACT OBSERVE ")]
    assert len(reads) == len(result["react_observations"]) == (1 if expected is None else 2)
    assert len(collector_calls) == (1 if case in ("noncompliant", "low_budget") else 2)


def test_a88_does_not_reevaluate_for_source_outside_missing_criterion(monkeypatch):
    lab = react_collection.a88_live_reads
    monkeypatch.delenv("ISO_A88_REACT_LIVE_READS", raising=False)
    initial = {"evidence_id": "E1", "evidence_type": "PROBE", "content": "{}"}
    unrelated = {"evidence_id": "E2", "evidence_type": "CONFIG", "content": "{}"}
    monkeypatch.setattr(database, "collect_user_evidence", lambda *_: ([initial, unrelated], {}))
    choices = iter(["read_probe_receipts", "finish", "read_configuration"])
    monkeypatch.setattr(react_collection, "select_tool", lambda *_:
                        react_collection.Decision(tool=next(choices), reason="fixture decision"))
    result = graph_builder.build_iso_agent_graph().invoke({
        "assessment_id": lab.ASSESSMENT, "control_id": "A.8.8", "objective": "Kiểm tra",
        "source_mode": "user_evidence_only", "react_enabled": True, "collected_evidences": [],
        "audit_trail": [],
    })
    assert result["audit_trail"].count("EVALUATE A88 CRITERIA") == 1
    assert result["compliance_status"] == "Insufficient Evidence"
    assert result["collected_evidences"] == [initial]
    assert result["react_observations"][-1]["evidence_ids"] == ["E2"]
    assert any('"reason": "no_relevant_sources"' in row for row in result["audit_trail"])
