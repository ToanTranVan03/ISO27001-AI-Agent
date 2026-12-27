from scripts.review_lynis import compare


def test_missing_lynis_package_never_matches():
    raw = dict(
        live_os_configuration='PRETTY_NAME="Debian"\nVERSION_ID="12"',
        live_package_versions="dpkg\t2\nbase-files\t1",
    )
    result = compare(raw, "os_fullname=Debian\nos_version=12\ninstalled_packages_array=|dpkg,3|")
    assert result["os"]["match"]
    assert not result["dpkg"]["match"]
    assert not result["base-files"]["match"]


def test_incomplete_index_defers_classification_and_preserves_retry():
    from agent_core import graph_builder, react_collection

    state = dict(
        control_id="A.8.32",
        source_mode="user_evidence_only",
        react_enabled=True,
        audit_trail=[],
        stored_source_counts={"read_inventory": 1},
        collected_evidences=[
            dict(evidence_id="P", evidence_type="PROBE", source="sample", content="{}")
        ],
        react_observations=[],
        react_finished=True,
        react_deadline=float("inf"),
    )
    result = graph_builder.node_verify(graph_builder.node_evaluate(state))
    assert result["compliance_status"] == "Insufficient Evidence"
    assert result["validated_evidence_ids"] == []
    assert react_collection.reconsider_evidence(result)["react_feedback"]


def test_dependency_is_scoped_and_failed_read_cannot_unlock(monkeypatch):
    import json
    from uuid import uuid4

    import pytest

    from agent_core.react_collection import prerequisite_met, react_observe
    from agent_core.reader_policy import prerequisites

    aid = str(uuid4())
    source, target = "read_inventory", "read_configuration"
    policy = dict(assessment_id=aid, control_id="A.8.25", before=source, after=target)
    monkeypatch.setenv("ISO_READER_POLICY", json.dumps(policy))
    assert not prerequisites(str(uuid4()), "A.8.25")
    assert not prerequisites(aid, "A.8.28")
    state = dict(
        assessment_id=aid,
        control_id="A.8.25",
        source_mode="user_evidence_only",
        reader_prerequisites=prerequisites(aid, "A.8.25"),
        react_tool=target,
    )
    row = dict(
        tool=source, status="tool_error", evidence_ids=[], assessment_id=aid, control_id="A.8.25"
    )
    state["react_observations"] = [row]
    with pytest.raises(ValueError, match="Unauthorized"):
        react_observe(state)
    row.update(status="new_sources", evidence_ids=["A"], assessment_id=str(uuid4()))
    assert not prerequisite_met(state, target)
    row["assessment_id"] = aid
    assert prerequisite_met(state, target)
    monkeypatch.setenv("ISO_READER_POLICY", json.dumps(dict(policy, after="invalid")))
    with pytest.raises(ValueError):
        prerequisites(aid, "A.8.25")
