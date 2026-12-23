from contextlib import nullcontext
from unittest.mock import Mock

from agent_core import react_collection
from backend import database


def test_authoritative_index_includes_empty_stored_buckets(monkeypatch):
    cursor = Mock()
    cursor.fetchall.return_value = [("EVID_PROBE", "a8-capture://trial", "")]
    connection = Mock()
    connection.cursor.return_value = nullcontext(cursor)
    monkeypatch.setattr(database, "get_connection", lambda: nullcontext(connection))
    counts = database.evidence_source_index("A.8.15", "isolated")
    assert counts == {"read_probe_receipts": 1, "read_inventory": 0, "read_configuration": 0}
    state = {
        "assessment_id": "isolated",
        "control_id": "A.8.15",
        "stored_source_counts": counts,
        "react_feedback": "missing evidence",
    }
    monkeypatch.setattr(react_collection.github_reads, "available", lambda *a: False)
    monkeypatch.setattr(react_collection.a88_live_reads, "available", lambda *a: False)
    monkeypatch.setattr(react_collection.a819_live_reads, "available", lambda *a: False)
    assert react_collection.remaining_tools(state) == ["read_probe_receipts"]


def test_legacy_unknown_index_and_external_tools_remain_available(monkeypatch):
    monkeypatch.setattr(react_collection.github_reads, "available", lambda *a: True)
    monkeypatch.setattr(react_collection.a88_live_reads, "available", lambda *a: False)
    monkeypatch.setattr(react_collection.a819_live_reads, "available", lambda *a: False)
    state = {"assessment_id": "isolated", "control_id": "A.8.32"}
    assert set(react_collection.TOOLS) <= set(react_collection.remaining_tools(state))
    state["stored_source_counts"] = dict.fromkeys(react_collection.TOOLS, 0)
    assert set(react_collection.remaining_tools(state)) == set(react_collection.github_reads.TOOLS)


def test_empty_tools_are_not_reported_as_exhausted_read_budget(monkeypatch):
    state = {
        "assessment_id": "isolated",
        "control_id": "A.8.15",
        "audit_trail": [],
        "stored_source_counts": dict.fromkeys(react_collection.TOOLS, 0),
    }
    monkeypatch.setattr(react_collection.github_reads, "available", lambda *a: False)
    monkeypatch.setattr(react_collection.a88_live_reads, "available", lambda *a: False)
    monkeypatch.setattr(react_collection.a819_live_reads, "available", lambda *a: False)
    result = react_collection.react_decide(state)
    assert not result["react_observations"]
    assert result["audit_trail"] == ["REACT STOP: no_eligible_tools"]
