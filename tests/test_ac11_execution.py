from copy import deepcopy
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from pydantic import ValidationError

from compliance_ai import ac11 as lab


@pytest.fixture
def sample():
    proposer, operator, approver, verifier = (uuid4() for _ in range(4))
    binding = lab.Binding(
        company_id=uuid4(),
        assessment_id=uuid4(),
        asset_id=uuid4(),
        vm_id=uuid4(),
        checkpoint_id=uuid4(),
        user_sid="S-1-5-21-1-2-3-1001",
    )
    observation = lab.Observation(
        binding=binding,
        observed_at=datetime.now(UTC),
        seconds=900,
        checkpoint_valid=True,
        source="MOCK_TEST_ONLY",
        revision=1,
    )
    transport = lab.MockTransport(observation)
    doc = lab.propose(binding, proposer, operator, 300, "research-v1", "a" * 64, transport)
    return doc, transport, proposer, operator, approver, verifier


def approved(sample):
    doc, transport, proposer, operator, approver, verifier = sample
    lab.approve(doc, approver, "consultant", "Duyệt giả lập đúng kế hoạch và phục hồi")
    return doc, transport, proposer, operator, approver, verifier


def test_full_cycle_and_source_integrity(sample):
    doc, transport, _, operator, approver, verifier = approved(sample)
    plan = lab.Plan.model_validate(doc["plan"])
    assert lab.guard(doc, plan.binding.company_id, plan.binding.assessment_id, "a" * 64) == plan
    lab.execute(doc, operator, transport)
    assert doc["state"] == "WAITING_VERIFICATION" and doc["compliance_status"] == "NON_COMPLIANT"
    lab.measure(doc, operator, transport)
    assert doc["state"] == "AWAITING_VERIFICATION"
    lab.verify(doc, verifier, "verifier", "Đã đọc độc lập đúng đích và mục tiêu")
    assert doc["state"] == "VERIFIED"
    lab.recover(doc, approver, transport)
    assert doc["state"] == "ROLLED_BACK" and transport.current.seconds == 900
    assert not doc["actual_lab_execution"] and doc["transport"] == "MOCK_TEST_ONLY"
    assert all(e["sha256"] == lab.digest(e["payload"]) for e in doc["evidence"])
    assert [t["node"] for t in doc["agent_trace"]] == ["AC11_READ", "AC11_RUBRIC_PLAN"]


@pytest.mark.parametrize(
    "behavior,state",
    [
        ("ok", "AWAITING_VERIFICATION"),
        ("false_success", "REWORK"),
        ("wrong_value", "REWORK"),
        ("failure", "FAILED"),
        ("timeout", "UNKNOWN_OUTCOME"),
        ("unknown", "UNKNOWN_OUTCOME"),
        ("disconnect", "UNKNOWN_OUTCOME"),
    ],
)
def test_execution_outcomes_and_at_most_once(sample, behavior, state):
    doc, transport, _, operator, _, _ = approved(sample)
    transport.behavior = behavior
    lab.execute(doc, operator, transport)
    if doc["state"] == "WAITING_VERIFICATION":
        lab.measure(doc, operator, transport)
    assert doc["state"] == state
    before = transport.calls.count("apply")
    lab.execute(doc, operator, transport)
    assert transport.calls.count("apply") == before


@pytest.mark.parametrize(
    "field", ["company_id", "assessment_id", "asset_id", "vm_id", "checkpoint_id"]
)
def test_identity_and_hash_guard(sample, field):
    doc, _, _, _, _, _ = sample
    plan = lab.Plan.model_validate(doc["plan"])
    changed = deepcopy(doc)
    changed["plan"]["binding"][field] = str(uuid4())
    with pytest.raises(ValueError):
        lab.guard(changed, plan.binding.company_id, plan.binding.assessment_id, "a" * 64)


def test_missing_approval_expiry_drift_and_role(sample):
    doc, transport, proposer, operator, approver, verifier = sample
    for actor in (proposer, operator):
        with pytest.raises(ValueError):
            lab.approve(doc, actor, "consultant", "Không được tự phê duyệt")
    with pytest.raises(ValueError):
        lab.execute(doc, operator, transport)
    assert "apply" not in transport.calls
    lab.approve(doc, approver, "consultant", "Duyệt giả lập đúng phạm vi")
    plan = lab.Plan.model_validate(doc["plan"])
    with pytest.raises(ValueError):
        lab.guard(doc, plan.binding.company_id, plan.binding.assessment_id, "b" * 64)
    with pytest.raises(ValueError):
        lab.guard(
            doc, plan.binding.company_id, plan.binding.assessment_id, "a" * 64, plan.expires_at
        )
    with pytest.raises(ValueError):
        lab.verify(doc, verifier, "verifier", "Chưa có nguồn mới hợp lệ")
    transport.current = transport.current.model_copy(update={"seconds": 600})
    lab.execute(doc, operator, transport)
    assert doc["state"] == "BLOCKED" and "apply" not in transport.calls


@pytest.mark.parametrize("change", ["wrong_asset", "checkpoint", "stale", "missing"])
def test_bad_after_read_does_not_pass(sample, change):
    doc, transport, _, operator, _, _ = approved(sample)
    lab.execute(doc, operator, transport)
    if change == "wrong_asset":
        transport.current = transport.current.model_copy(
            update={"binding": transport.current.binding.model_copy(update={"asset_id": uuid4()})}
        )
    elif change == "checkpoint":
        transport.current = transport.current.model_copy(update={"checkpoint_valid": False})
    elif change == "stale":
        old = transport.current.model_copy(
            update={"observed_at": datetime.now(UTC) - timedelta(hours=1)}
        )
        transport.read = lambda _: old
    else:
        transport.behavior = "disconnect"
    lab.measure(doc, operator, transport)
    assert doc["state"] in ("REWORK", "UNKNOWN_OUTCOME")


@pytest.mark.parametrize(
    "behavior,state",
    [
        ("ok", "ROLLED_BACK"),
        ("recovery_false_success", "RECOVERY_FAILED"),
        ("recovery_failure", "RECOVERY_FAILED"),
        ("recovery_timeout", "UNKNOWN_OUTCOME"),
    ],
)
def test_recovery_requires_new_source(sample, behavior, state):
    doc, transport, _, operator, approver, verifier = approved(sample)
    lab.execute(doc, operator, transport)
    lab.measure(doc, operator, transport)
    lab.verify(doc, verifier, "verifier", "Đã đọc nguồn đo độc lập")
    transport.behavior = behavior
    with pytest.raises(ValueError):
        lab.recover(doc, operator, transport)
    lab.recover(doc, approver, transport)
    assert doc["state"] == state
    count = transport.calls.count("recover")
    lab.recover(doc, approver, transport)
    assert transport.calls.count("recover") == count


def test_typed_contract_rejects_raw_command(sample):
    doc = sample[0]
    for extra in ({"command": "arbitrary"}, {"tool": "shell"}, {"execution_mode": "SIMULATION"}):
        with pytest.raises(ValidationError):
            lab.Plan.model_validate(doc["plan"] | extra)
    assert lab.unavailable()["state"] == "BLOCKED"


def test_verifier_rejects_missing_tampered_or_stale_source(sample):
    doc, transport, _, operator, _, verifier = approved(sample)
    lab.execute(doc, operator, transport)
    lab.measure(doc, operator, transport)
    for variant in ("missing", "tampered", "stale"):
        other = deepcopy(doc)
        if variant == "missing":
            other["evidence"] = other["evidence"][:1]
        elif variant == "tampered":
            other["evidence"][-1]["payload"]["seconds"] = 900
        else:
            source = other["evidence"][-1]
            source["payload"]["observed_at"] = (
                datetime.now(UTC) - timedelta(minutes=10)
            ).isoformat()
            source["sha256"] = lab.digest(source["payload"])
        with pytest.raises(ValueError):
            lab.verify(other, verifier, "verifier", "Đã xem kỹ nguồn đo này")


def test_recovery_never_overwrites_external_drift(sample):
    doc, transport, _, operator, approver, _ = approved(sample)
    lab.execute(doc, operator, transport)
    lab.measure(doc, operator, transport)
    transport.current = transport.current.model_copy(update={"seconds": 600, "revision": 50})
    lab.recover(doc, approver, transport)
    assert doc["state"] == "BLOCKED" and "recover" not in transport.calls


def test_invalid_checkpoint_and_expired_before_are_not_plannable(sample):
    _, transport, proposer, operator, _, _ = sample
    for changes in (
        {"checkpoint_valid": False},
        {"observed_at": datetime.now(UTC) - timedelta(minutes=10)},
    ):
        current = transport.current.model_copy(update=changes)
        transport.read = lambda _: current
        with pytest.raises(ValueError):
            lab.propose(
                current.binding, proposer, operator, 300, "research-v1", "a" * 64, transport
            )


def test_export_keeps_verification_sources_before_recovery(sample):
    from backend.ac11_export import remediation_view

    doc, transport, _, operator, approver, verifier = approved(sample)
    lab.execute(doc, operator, transport)
    lab.measure(doc, operator, transport)
    lab.verify(doc, verifier, "verifier", "Đã đọc đúng nguồn tại lúc xác minh")
    verified_sources = [e["evidence_id"] for e in doc["evidence"]]
    lab.recover(doc, approver, transport)
    report = remediation_view(doc)
    verification = report["records"][0]["document"]["actions"][0]["verifications"][0]
    assert len(doc["evidence"]) == 3
    assert [e["evidence_id"] for e in verification["evidence_at_verification"]] == verified_sources
    assert doc["evidence"][-1]["evidence_id"] not in verified_sources
