import json

from agent_core.react_trace import summarize_execution_trace


def test_trace_exposes_actual_options_and_observed_structure_without_inventing_provider():
    options = ["read_inventory", "read_configuration"]
    summaries = [dict(evidence_id="SOURCE-1", columns=["employee_id", "period"], facts={})]
    trail = [
        "REACT DECISION " + json.dumps(dict(allowed_tools=options, outcome="selected")),
        "REACT OBSERVE "
        + json.dumps(
            dict(
                tool="read_inventory",
                status="new_sources",
                evidence_ids=["SOURCE-1"],
                source_summaries=summaries,
            )
        ),
    ]
    result = summarize_execution_trace(trail)
    assert result["react_steps"][0]["allowed_tools"] == options
    assert result["react_steps"][1]["source_summaries"] == summaries
    assert result["execution_mode"] == "REACT_TRACE"
