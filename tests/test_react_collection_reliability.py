import time

import ollama

from agent_core import graph_builder, react_collection


def state():
    return dict(
        control_id="A.8.8",
        assessment_id="isolated-test",
        source_mode="user_evidence_only",
        objective="Research rubric",
        react_enabled=True,
        collected_evidences=[],
        audit_trail=[],
        stored_source_counts={
            "read_configuration": 1,
            "read_inventory": 0,
            "read_probe_receipts": 0,
        },
    )


def test_r07_finish_is_reconsidered_without_forcing_a_tool(monkeypatch):
    s = state()
    calls = []

    def choose(*args, **kwargs):
        calls.append(kwargs)
        return react_collection.Decision(
            tool="finish" if len(calls) == 1 else "read_configuration", reason="trial"
        )

    monkeypatch.setattr(react_collection, "select_tool", choose)
    result = react_collection.react_decide(s)
    assert result["react_tool"] == "read_configuration" and len(calls) == 2
    assert react_collection.remaining_tools(s) == ["read_configuration"]


def test_r09_unread_metadata_cannot_be_treated_as_contradiction_content():
    s = state()
    s["control_record_report"] = {
        "protocol": "control-record-rules-v1",
        "conclusion": "Non-Compliant",
    }
    s.update(
        compliance_status="Non-Compliant",
        confidence=1,
        rationale="read adverse source",
        proposed_evidence_ids=["observed"],
        collected_evidences=[
            {"evidence_id": "observed", "evidence_type": "EVID_PROBE", "content": "observed"}
        ],
    )
    result = graph_builder.node_verify(s)
    assert result["compliance_status"] == "Insufficient Evidence"
    assert result['confidence'] == 0.0
    assert result["react_finished"] is True
    assert any(
        "CONTROL CRITERIA REPORT " in e and "Insufficient Evidence" in e
        for e in result["audit_trail"]
    )
    s["stored_source_counts"]["read_configuration"] = 0
    s["compliance_status"] = "Non-Compliant"
    assert graph_builder.node_verify(s)["compliance_status"] == "Non-Compliant"


def test_provider_retry_bounded_and_errors_retained(monkeypatch):
    s = state()
    calls = []

    def choose(*a, **kw):
        calls.append(1)
        raise ollama.ResponseError("synthetic server error", status_code=503)

    monkeypatch.setattr(react_collection, "select_tool", choose)
    result = react_collection.react_decide(s)
    assert len(calls) == 2 and result["react_tool"] == ""
    assert sum("provider_error" in row for row in result["audit_trail"]) == 2


def test_expired_budget_and_no_index_do_not_force_collection(monkeypatch):
    s = state()
    s["react_deadline"] = time.monotonic() - 1
    monkeypatch.setattr(
        react_collection, "select_tool", lambda *a, **kw: (_ for _ in ()).throw(AssertionError())
    )
    assert react_collection.react_decide(s)["react_tool"] == ""


def test_initial_complete_and_unknown_index_do_not_force_all_reads(monkeypatch):
    for initial in (False, True):
        s = state()
        if initial:
            s["collected_evidences"] = [{"evidence_id": "ready", "content": "ready"}]
        else:
            s.pop("stored_source_counts")
        calls = []

        def finish(*a, **kw):
            calls.append(1)
            return react_collection.Decision(tool="finish", reason="ready for evaluation")

        monkeypatch.setattr(react_collection, "select_tool", finish)
        assert react_collection.react_decide(s)["react_finished"]
        assert len(calls) == 1


def test_provider_client_error_is_not_retried(monkeypatch):
    s = state()
    calls = []

    def bad_request(*a, **kw):
        calls.append(1)
        raise ollama.ResponseError("synthetic request error", status_code=400)

    monkeypatch.setattr(react_collection, "select_tool", bad_request)
    result = react_collection.react_decide(s)
    assert len(calls) == 1 and result["react_tool"] == ""
    assert '"http_status": 400' in result["audit_trail"][0]


def test_attempted_bucket_is_not_covered_after_error_or_partial_read():
    for status, n in (("tool_error", 0), ("no_new_sources", 0), ("new_sources", 1)):
        s = state()
        s["stored_source_counts"]["read_configuration"] = 2
        s.update(
            react_observations=[dict(tool="read_configuration", status=status)],
            collected_evidences=[dict(evidence_id="probe", evidence_type="EVID_PROBE",
                                      content="observed")]
            + [dict(evidence_id="one", content="first") for _ in range(n)],
            proposed_evidence_ids=["probe"], compliance_status="Non-Compliant",
            rationale="adverse", confidence=1.0,
            control_record_report={"conclusion": "Non-Compliant"},
        )
        assert react_collection.remaining_tools(s) == ['read_configuration']
        result = graph_builder.node_verify(s)
        assert result["compliance_status"] == "Insufficient Evidence"
        assert result["control_record_report"]["conclusion"] == "Insufficient Evidence"
        assert result["validated_evidence_ids"] == ["probe"]
        assert "read_configuration" in result["audit_trail"][-3]


def test_incomplete_stored_reader_can_be_retried_only_once():
    s = state()
    s['react_observations'] = [dict(tool='read_configuration', status='tool_error')]
    assert react_collection.remaining_tools(s) == ['read_configuration']
    s['react_observations'].append(dict(tool='read_configuration', status='tool_error'))
    assert react_collection.remaining_tools(s) == []


def test_generic_record_feedback_identifies_missing_evidence_without_answer_key():
    s = state()
    s.update(react_deadline=time.monotonic() + 10, react_observations=[], audit_trail=[],
             rationale='general scope', control_record_report={'criteria': [
                 {'conclusion': 'Insufficient Evidence', 'missing_evidence': ['Missing original submissions']}]})
    result = react_collection.reconsider_evidence(s)
    assert result['react_feedback'] == 'Missing original submissions'
    assert 'expected' not in result['react_feedback']


def test_sufficient_preloaded_sources_need_no_redundant_reads():
    s = state()
    s.update(react_observations=[dict(tool="read_configuration", status="no_new_sources")],
             collected_evidences=[dict(evidence_id="v", content="adverse")],
             proposed_evidence_ids=["v"], compliance_status="Non-Compliant", confidence=1.0)
    assert graph_builder.node_verify(s)["compliance_status"] == "Non-Compliant"
