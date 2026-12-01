import hashlib
import json
from uuid import uuid4

import pytest

from agent_core import a88_criteria, graph_builder, react_collection
from backend import database, team_api
from evidence_collectors import a88_live_reads


VM = "isolated-fixture-vm"
ASSESSMENT = a88_live_reads.ASSESSMENT
FIRST = "2026-11-01T20:00:00+07:00"
SECOND = "2026-11-08T20:00:00+07:00"
END = "2026-11-15T20:00:00+07:00"


def source(criterion, role, *, asset=VM, assessment=ASSESSMENT, **facts):
    raw = json.dumps({
        "protocol": a88_criteria.PROTOCOL, "rubric_version": a88_criteria.VERSION,
        "assessment_id": assessment, "asset_id": asset, "control_id": "A.8.8",
        "criterion_id": criterion, "role": role, **facts,
    })
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return dict(evidence_id="WEB-" + digest[:32], sha256_hash=digest,
                source="upload-source://fixture", evidence_type="EVID_TECH_VULN_CONFIG",
                content=json.dumps({"content": raw}))


def scan_sources():
    scan = a88_criteria.SCAN
    mapping = dict(scope="one fixture VM", scanner="test-only", feed="fixture feed")
    return [
        source(scan, "policy", **mapping, effective_at=FIRST, due_at=[FIRST, SECOND], period_end=END),
        *[source(scan, "history", **mapping, due_at=period, observed_at=period,
                 is_simulated=False, outcome="completed", tool_version="fixture",
                 feed_version="fixture", result_reference="synthetic test case") for period in (FIRST, SECOND)],
    ]


def patch_sources(*, install_present=False):
    patch = a88_criteria.PATCH
    mapping = dict(os_family="Debian", patch_id="test-only")
    return [
        source(patch, "before", **mapping, observed_at=FIRST, patch_present=False, os_build="1"),
        source(patch, "execution", **mapping, approved_at=FIRST, executed_at=SECOND,
               approval_reference="fixture-approval", status="succeeded"),
        source(patch, "after", **mapping, observed_at=END, patch_present=install_present,
               os_build="2" if install_present else "1", reboot_state="completed", health="ok"),
    ]


def graph(monkeypatch, sources, make_proposal=None):
    monkeypatch.setenv("ISO_A88_REACT_LIVE_READS", "1")
    monkeypatch.setenv("ISO_A88_CRITERIA_VM_ASSET_ID", VM)
    monkeypatch.setattr(database, "collect_user_evidence", lambda *_: (sources, {}))
    monkeypatch.setattr(react_collection, "select_tool", lambda state, *_: react_collection.Decision(
        tool="finish" if state["react_observations"] else "read_probe_receipts", reason="fixture"))

    class Client:
        def __init__(self, **_):
            assert make_proposal is not None

        def chat(self, *, messages, **_):
            observations = json.loads(messages[1]["content"])["criteria"]
            return {"message": {"content": json.dumps({"criteria": make_proposal(observations)})}}

    monkeypatch.setattr(graph_builder.ollama, "Client", Client)
    result = graph_builder.build_iso_agent_graph().invoke({
        "assessment_id": ASSESSMENT, "control_id": "A.8.8", "objective": "Kiểm tra theo rubric",
        "source_mode": "user_evidence_only", "react_enabled": True, "collected_evidences": [],
        "audit_trail": [],
    })
    return result, a88_criteria.saved_report(result["audit_trail"])


def proposal(input_rows):
    return [
        {"criterion_id": row["criterion_id"], "evidence_ids": row["evidence_ids"].copy(),
         "conclusion": a88_criteria.PASS if row["criterion_id"] == a88_criteria.SCAN else a88_criteria.FAIL}
        for row in input_rows
    ]


def test_both_missing_without_source_in_main_graph(monkeypatch):
    result, report = graph(monkeypatch, [])
    assert result["compliance_status"] == a88_criteria.MISSING
    assert [row["conclusion"] for row in report["criteria"]] == [a88_criteria.MISSING] * 2
    assert all(row["missing_evidence"] and row["evidence_ids"] == [] for row in report["criteria"])
    assert all(row["gate"] == "rubric_direct" for row in report["criteria"])


def test_unverified_scan_does_not_stop_model_reviewing_valid_patch(monkeypatch):
    def classify(rows):
        assert [row["criterion_id"] for row in rows] == [a88_criteria.PATCH]
        assert rows[0]["patch_evidence"]["after_measurement"]["patch_present"] is False
        return proposal(rows)

    _, report = graph(monkeypatch, scan_sources()[:2] + patch_sources(), classify)
    scan, patch = report["criteria"]
    assert scan["gate"] == "rubric_direct" and scan["conclusion"] == a88_criteria.MISSING
    assert scan["decision_source"] == "a88_scan_evidence_validation"
    assert patch["gate"] == "accepted" and patch["conclusion"] == a88_criteria.FAIL


def test_different_criterion_results_derive_control_conclusion(monkeypatch):
    scan, patch = scan_sources(), patch_sources()
    result, report = graph(monkeypatch, scan + patch, proposal)
    assert result["compliance_status"] == "Partially Compliant"
    assert [row["conclusion"] for row in report["criteria"]] == [a88_criteria.PASS, a88_criteria.FAIL]
    for row, sources in zip(report["criteria"], (scan, patch)):
        assert row["gate"] == "accepted" and row["missing_evidence"] == []
        assert row["evidence_ids"] == [source["evidence_id"] for source in sources]


@pytest.mark.parametrize("bad", ["other_criterion", "wrong_scope", "not_in_run", "rubric"])
def test_criterion_gate_rejects_model_proposal(monkeypatch, bad):
    foreign = source(a88_criteria.SCAN, "policy", asset="other asset", assessment=str(uuid4()))

    def choose(rows):
        output = proposal(rows)
        if bad == "rubric":
            output[0]["conclusion"] = a88_criteria.FAIL
        else:
            output[0]["evidence_ids"].append({
                "other_criterion": output[1]["evidence_ids"][0],
                "wrong_scope": foreign["evidence_id"], "not_in_run": "unknown",
            }[bad])
        return output

    result, report = graph(monkeypatch, scan_sources() + patch_sources() + [foreign], choose)
    blocked, accepted = report["criteria"]
    assert result["compliance_status"] == a88_criteria.MISSING
    assert blocked["conclusion"] is None and blocked["gate"] == "blocked"
    assert blocked["block_reason"] == ("criterion_rubric_mismatch" if bad == "rubric"
                                        else "criterion_citation_mismatch")
    assert foreign["evidence_id"] not in blocked["evidence_ids"]
    assert accepted["conclusion"] == a88_criteria.FAIL
    assert result["validated_evidence_ids"] == accepted["evidence_ids"]


def test_one_retry_keeps_block_reason_and_accepts_valid_proposal(monkeypatch):
    attempts = []

    def choose(rows):
        output = proposal(rows)
        attempts.append(output)
        if len(attempts) == 1:
            output[1]["evidence_ids"].pop()
        return output

    result, report = graph(monkeypatch, scan_sources() + patch_sources(), choose)
    trail = [json.loads(event.removeprefix("A88 CRITERIA MODEL PROPOSAL "))
             for event in result["audit_trail"] if event.startswith("A88 CRITERIA MODEL PROPOSAL ")]
    assert [event["blocked"] for event in trail] == [{a88_criteria.PATCH: "criterion_citation_mismatch"}, {}]
    assert result["compliance_status"] == "Partially Compliant"
    assert all(row["gate"] == "accepted" for row in report["criteria"])


def test_incomplete_or_conflicting_evidence_stays_missing():
    scan, patch = scan_sources(), patch_sources(install_present=True)
    report = a88_criteria.findings(scan[:2] + patch, ASSESSMENT, vm_asset=VM)
    assert [row["conclusion"] for row in report["criteria"]] == [a88_criteria.MISSING, a88_criteria.PASS]
    assert a88_criteria.aggregate(report["criteria"]) == a88_criteria.MISSING
    report = a88_criteria.findings(scan + [scan[2]] + patch, ASSESSMENT, vm_asset=VM)
    assert report["criteria"][0]["conclusion"] == a88_criteria.MISSING


def test_patch_prompt_preserves_success_receipt_and_negative_after_measurement(monkeypatch):
    patch = patch_sources()

    def classify(rows):
        observation = rows[1]["patch_evidence"]
        assert observation["execution_receipt"] == {"evidence_id": patch[1]["evidence_id"], "status": "succeeded"}
        assert observation["after_measurement"]["evidence_id"] == patch[2]["evidence_id"]
        assert observation["after_measurement"]["patch_present"] is False
        assert observation["measurement_validity"] == {
            "status": "verified", "target_vm": VM, "same_vm": True,
            "same_patch": True, "patch_id": "test-only", "observed_at": END, "after_execution": True,
        }
        return proposal(rows)

    result, report = graph(monkeypatch, scan_sources() + patch, classify)
    assert report["criteria"][1]["conclusion"] == a88_criteria.FAIL
    assert result["compliance_status"] == "Partially Compliant"


@pytest.mark.parametrize("invalid", ["missing", "foreign_vm", "wrong_patch", "stale", "conflict"])
def test_invalid_after_measurement_cannot_prove_patch(invalid):
    patch = patch_sources(install_present=True)
    mapping = {"os_family": "Debian", "patch_id": "test-only"}
    if invalid == "missing":
        patch.pop()
    elif invalid == "conflict":
        patch[1] = source(a88_criteria.PATCH, "execution", **mapping, approved_at=FIRST,
                          executed_at=SECOND, approval_reference="fixture-approval", status="failed")
    else:
        if invalid == "wrong_patch":
            mapping["patch_id"] = "another-patch"
        patch[2] = source(a88_criteria.PATCH, "after", **mapping, patch_present=True, os_build="2",
                          reboot_state="completed", health="ok", observed_at=FIRST if invalid == "stale" else END,
                          asset="foreign-vm" if invalid == "foreign_vm" else VM)
    report = a88_criteria.findings(patch, ASSESSMENT, vm_asset=VM)["criteria"][1]
    observation = report["patch_evidence"]
    assert observation["measurement_validity"]["status"] == "unverified"
    assert report["conclusion"] == a88_criteria.MISSING
    if invalid in ("missing", "foreign_vm"):
        assert observation["after_measurement"] is None
    if invalid == "foreign_vm":
        assert patch[2]["evidence_id"] not in report["evidence_ids"]


@pytest.mark.parametrize("conflict", [False, True])
def test_missing_or_conflicting_patch_is_decided_before_model(monkeypatch, conflict):
    patch = patch_sources(install_present=True)
    if conflict:
        patch[1] = source(a88_criteria.PATCH, "execution", os_family="Debian", patch_id="test-only",
                          approved_at=FIRST, executed_at=SECOND,
                          approval_reference="fixture-approval", status="failed")
    else:
        patch.pop()

    def classify(rows):
        assert [row["criterion_id"] for row in rows] == [a88_criteria.SCAN]
        return proposal(rows)

    result, report = graph(monkeypatch, scan_sources() + patch, classify)
    row = report["criteria"][1]
    assert row["conclusion"] == a88_criteria.MISSING and row["gate"] == "rubric_direct"
    assert row["evidence_ids"] == [source["evidence_id"] for source in patch]
    rule_index, = [i for i, event in enumerate(result["audit_trail"]) if event.startswith(a88_criteria.RULE_TRACE)]
    proposal_index, = [i for i, event in enumerate(result["audit_trail"])
                       if event.startswith("A88 CRITERIA MODEL PROPOSAL ")]
    assert rule_index < proposal_index
    assert result["compliance_status"] == a88_criteria.MISSING


def test_out_of_scope_model_proposal_cannot_replace_direct_rubric_decision(monkeypatch):
    def classify(rows):
        assert [row["criterion_id"] for row in rows] == [a88_criteria.SCAN]
        return [{"criterion_id": a88_criteria.PATCH, "conclusion": a88_criteria.FAIL, "evidence_ids": []}]

    result, report = graph(monkeypatch, scan_sources() + patch_sources()[:2], classify)
    scan, patch = report["criteria"]
    assert scan["gate"] == "blocked" and scan["block_reason"] == "invalid_criterion_schema"
    assert patch["gate"] == "rubric_direct" and patch["conclusion"] == a88_criteria.MISSING
    assert result["compliance_status"] == a88_criteria.MISSING


def test_report_endpoint_preserves_legacy_and_exposes_new_criteria(monkeypatch):
    job_id = uuid4()
    monkeypatch.setattr(team_api, "job", lambda *_: {"job_id": str(job_id), "control_id": "A.8.8"})
    evaluation = {"conclusion": a88_criteria.MISSING, "audit_trail": ["EVALUATE", "REPORT"]}
    monkeypatch.setattr(team_api.teamwork, "get_job_evaluation", lambda *_: evaluation)
    old = team_api.job_report(job_id, {"user_id": "fixture"})
    assert "criterion_report" not in old and old["conclusion"] == a88_criteria.MISSING
    criteria = a88_criteria.findings([], ASSESSMENT)
    evaluation["audit_trail"].insert(1, a88_criteria.TRACE + json.dumps(criteria))
    assert team_api.job_report(job_id, {"user_id": "fixture"})["criterion_report"] == criteria
