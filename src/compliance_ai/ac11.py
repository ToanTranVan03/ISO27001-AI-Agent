"""Windows lab action contract. No host commands or remote transport in this module."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime, timedelta
from typing import Any, Literal, Protocol, TypedDict
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Binding(Contract):
    company_id: UUID
    assessment_id: UUID
    asset_id: UUID
    vm_id: UUID
    checkpoint_id: UUID
    user_sid: str = Field(pattern=r"^S-1-5-21-\d+-\d+-\d+-\d+$")
    # Omit absent legacy fields so pre-existing plan/source hashes remain unchanged.
    profile_id: str | None = Field(
        default=None, pattern=r"^[A-Za-z0-9_.-]{3,80}$", exclude_if=lambda value: value is None
    )


class Observation(Contract):
    binding: Binding
    observed_at: AwareDatetime
    seconds: int = Field(ge=60, le=900, strict=True)
    active: Literal[True] = True
    secure: Literal[True] = True
    checkpoint_valid: bool
    source: Literal["MOCK_TEST_ONLY", "WINRM", "HYPERV_DIRECT"]
    revision: int = Field(ge=1)


class Plan(Contract):
    id: UUID = Field(default_factory=uuid4)
    binding: Binding
    control: Literal["A.8.9"] = "A.8.9"
    criterion: Literal["windows_screen_lock_timeout"] = "windows_screen_lock_timeout"
    execution_mode: Literal["LAB"] = "LAB"
    policy_version: str = Field(min_length=3, max_length=100)
    version: Literal[1] = 1
    tool: Literal["set_screen_lock_timeout"] = "set_screen_lock_timeout"
    script_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    before: Observation
    target_seconds: int = Field(ge=60, le=900, strict=True)
    requested_by: UUID
    operator: UUID
    expires_at: AwareDatetime
    recovery: Literal["restore_exact_checkpoint"] = "restore_exact_checkpoint"

    @model_validator(mode="after")
    def coherent(self) -> Plan:
        if self.before.binding != self.binding or not self.before.checkpoint_valid:
            raise ValueError("Định danh nguồn/checkpoint không khớp kế hoạch.")
        if self.target_seconds >= self.before.seconds:
            raise ValueError(
                "Chỉ cho phép siết timeout; không nới cấu hình hoặc ghi lại cùng giá trị."
            )
        if (
            not self.before.observed_at
            < self.expires_at
            <= self.before.observed_at + timedelta(hours=1)
        ):
            raise ValueError("Thời hạn kế hoạch không được quá một giờ từ nguồn ban đầu.")
        return self


def digest(value: object) -> str:
    if isinstance(value, BaseModel):
        value = value.model_dump(mode="json")
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    ).hexdigest()


class Transport(Protocol):
    provenance: str

    def read(self, binding: Binding) -> Observation: ...

    def apply(self, plan: Plan) -> bool: ...

    def recover(self, plan: Plan) -> bool: ...


class MockTransport:
    """Explicit test double, no networking, PowerShell, registry, or hypervisor access."""

    provenance = "MOCK_TEST_ONLY"

    def __init__(self, current: Observation, behavior: str = "ok"):
        self.current = current
        self.behavior = behavior
        self.calls: list[str] = []

    def read(self, binding: Binding) -> Observation:
        self.calls.append("read")
        if self.behavior == "disconnect":
            raise ConnectionError("Test disconnect")
        self.current = self.current.model_copy(update={"observed_at": datetime.now(UTC)})
        return self.current

    def apply(self, plan: Plan) -> bool:
        self.calls.append("apply")
        if self.behavior in ("timeout", "unknown"):
            raise TimeoutError("Test unknown outcome")
        if self.behavior == "failure":
            return False
        if self.behavior != "false_success":
            self.current = self.current.model_copy(
                update={
                    "seconds": plan.target_seconds if self.behavior != "wrong_value" else 600,
                    "observed_at": datetime.now(UTC),
                    "revision": self.current.revision + 1,
                }
            )
        return True

    def recover(self, plan: Plan) -> bool:
        self.calls.append("recover")
        if self.behavior == "recovery_timeout":
            raise TimeoutError("Test recovery timeout")
        if self.behavior == "recovery_failure":
            return False
        if self.behavior != "recovery_false_success":
            self.current = plan.before.model_copy(
                update={
                    "observed_at": datetime.now(UTC),
                    "revision": self.current.revision + 1,
                }
            )
        return True


def envelope(observation: Observation) -> dict[str, Any]:
    raw = observation.model_dump(mode="json")
    return {"evidence_id": str(uuid4()), "sha256": digest(raw), "payload": raw}


class ProposalState(TypedDict, total=False):
    before: Observation
    plan: Plan


def propose(
    binding: Binding,
    actor: UUID,
    operator: UUID,
    seconds: int,
    policy: str,
    script_hash: str,
    transport: Transport,
) -> dict[str, Any]:
    """Read -> deterministic rubric -> typed proposal, through a bounded LangGraph."""
    from langgraph.graph import END, START, StateGraph

    def observe(state: ProposalState) -> ProposalState:
        return {"before": transport.read(binding)}

    def evaluate(state: ProposalState) -> ProposalState:
        before = state["before"]
        if before.binding != binding or before.source != transport.provenance:
            raise ValueError("Nguồn không thuộc đích hoặc transport đã đăng ký.")
        now = datetime.now(UTC)
        if not timedelta(0) <= now - before.observed_at <= timedelta(minutes=5):
            raise ValueError("Nguồn trước đã cũ hoặc ở tương lai; đọc lại trước khi đề xuất.")
        plan = Plan(
            binding=binding,
            before=before,
            target_seconds=seconds,
            requested_by=actor,
            operator=operator,
            policy_version=policy,
            script_sha256=script_hash,
            expires_at=now + timedelta(minutes=30),
        )
        return {"plan": plan}

    graph = StateGraph(ProposalState)
    graph.add_node("AC11_READ", observe)
    graph.add_node("AC11_RUBRIC_PLAN", evaluate)
    graph.add_edge(START, "AC11_READ")
    graph.add_edge("AC11_READ", "AC11_RUBRIC_PLAN")
    graph.add_edge("AC11_RUBRIC_PLAN", END)
    result = graph.compile().invoke({})
    plan = result["plan"]
    return {
        "id": str(plan.id),
        "plan": plan.model_dump(mode="json"),
        "plan_hash": digest(plan),
        "state": "WAITING_APPROVAL",
        "version": 1,
        "transport": transport.provenance,
        "actual_lab_execution": False,
        "is_synthetic": transport.provenance == "MOCK_TEST_ONLY",
        "compliance_status": "NON_COMPLIANT",
        "approval": None,
        "dry_run": {
            "passed": True,
            "plan_hash": digest(plan),
            "kind": "typed_delta_validation_only",
            "remote_script_executed": False,
        },
        "evidence": [envelope(plan.before)],
        "history": [
            {
                "at": datetime.now(UTC).isoformat(),
                "actor": str(actor),
                "event": "PROPOSE",
                "reason": "Đề xuất theo luật baseline nghiên cứu, chưa gọi Qwen.",
            }
        ],
        "agent_trace": [
            {
                "node": "AC11_READ",
                "tool": "read_screen_lock",
                "evidence_sha256": digest(plan.before),
            },
            {
                "node": "AC11_RUBRIC_PLAN",
                "status": "NON_COMPLIANT",
                "reason": "Timeout vượt baseline đề xuất; cần phê duyệt.",
            },
        ],
    }


def _event(doc: dict[str, Any], actor: UUID, event: str, reason: str) -> None:
    doc["history"].append(
        {"at": datetime.now(UTC).isoformat(), "actor": str(actor), "event": event, "reason": reason}
    )
    doc["version"] += 1


def guard(
    doc: dict[str, Any],
    tenant: UUID,
    assessment: UUID,
    script_hash: str,
    now: datetime | None = None,
) -> Plan:
    plan = Plan.model_validate(doc["plan"])
    if (
        plan.binding.company_id != tenant
        or plan.binding.assessment_id != assessment
        or digest(plan) != doc["plan_hash"]
        or plan.script_sha256 != script_hash
    ):
        raise ValueError("Sai doanh nghiệp/đợt/hash kế hoạch hoặc script đã đổi.")
    if (now or datetime.now(UTC)) >= plan.expires_at:
        raise ValueError("Kế hoạch/phê duyệt hết hạn; phải lập kế hoạch mới.")
    return plan


def approve(doc: dict[str, Any], actor: UUID, role: str, note: str) -> None:
    plan = Plan.model_validate(doc["plan"])
    if role != "consultant" or actor in (plan.requested_by, plan.operator):
        raise ValueError("Cần người duyệt riêng, khác người đề xuất và thực hiện.")
    if doc["state"] != "WAITING_APPROVAL" or len(note.strip()) < 10:
        raise ValueError("Sai trạng thái hoặc thiếu nhận xét phê duyệt.")
    doc["approval"] = {
        "actor": str(actor),
        "plan_hash": doc["plan_hash"],
        "at": datetime.now(UTC).isoformat(),
        "expires_at": plan.expires_at.isoformat(),
        "scope": "apply_and_restore_exact_checkpoint",
        "note": note,
    }
    doc["state"] = "APPROVED"
    _event(doc, actor, "APPROVE", note)


def _fresh(observation: Observation, plan: Plan, previous: Observation) -> bool:
    now = datetime.now(UTC)
    return (
        observation.binding == plan.binding
        and observation.source == previous.source
        and observation.checkpoint_valid
        and observation.revision > previous.revision
        and previous.observed_at <= observation.observed_at <= now
        and now - observation.observed_at <= timedelta(minutes=5)
    )


def execute(doc: dict[str, Any], actor: UUID, transport: Transport) -> None:
    plan = Plan.model_validate(doc["plan"])
    if actor != plan.operator:
        raise ValueError("Chỉ người thực hiện đã duyệt được chạy.")
    if doc.get("execution"):
        return  # At-most-once, including timeout/unknown; no blind retry.
    approval = doc.get("approval") or {}
    if (
        doc["state"] != "APPROVED"
        or not doc.get("dry_run", {}).get("passed")
        or doc.get("dry_run", {}).get("plan_hash") != doc["plan_hash"]
        or approval.get("plan_hash") != doc["plan_hash"]
        or not approval.get("actor")
        or approval.get("actor") in (str(plan.operator), str(plan.requested_by))
        or approval.get("expires_at") != plan.expires_at.isoformat()
        or approval.get("scope") != "apply_and_restore_exact_checkpoint"
    ):
        raise ValueError("Chưa có phê duyệt đúng hash/phạm vi/thời hạn.")
    doc["execution"] = {
        "started_at": datetime.now(UTC).isoformat(),
        "tool": plan.tool,
        "operator": str(actor),
        "status": "RUNNING",
    }
    doc["state"] = "RUNNING"
    try:
        current = transport.read(plan.binding)
        if (
            current.binding != plan.binding
            or current.source != transport.provenance
            or current.seconds != plan.before.seconds
            or current.revision != plan.before.revision
            or not current.checkpoint_valid
            or not timedelta(0) <= datetime.now(UTC) - current.observed_at <= timedelta(minutes=5)
        ):
            doc["state"] = "BLOCKED"
            doc["execution"]["status"] = "PRECONDITION_FAILED"
        else:
            ok = transport.apply(plan)
            if ok and transport.provenance in ("HYPERV_DIRECT", "WINRM"):
                doc["actual_lab_execution"] = True
            doc["execution"]["status"] = "SUCCEEDED" if ok else "FAILED"
            doc["state"] = "WAITING_VERIFICATION" if ok else "FAILED"
    except (TimeoutError, ConnectionError):
        doc["state"] = "UNKNOWN_OUTCOME"
        doc["execution"]["status"] = "UNKNOWN_OUTCOME"
    except (ValueError, PermissionError):
        doc["state"] = "BLOCKED"
        doc["execution"].update(
            status="PRECONDITION_FAILED",
            reason="Port từ chối định danh/profile/checkpoint, WhatIf hoặc script; không áp dụng.",
        )
    doc["execution"]["finished_at"] = datetime.now(UTC).isoformat()
    _event(
        doc,
        actor,
        "EXECUTE",
        "Công cụ thành công chưa phải xác minh; kết quả không rõ không tự chạy lại.",
    )


def measure(doc: dict[str, Any], actor: UUID, transport: Transport) -> None:
    plan = Plan.model_validate(doc["plan"])
    if actor != plan.operator or doc["state"] not in (
        "WAITING_VERIFICATION",
        "UNKNOWN_OUTCOME",
        "REWORK",
        "AWAITING_VERIFICATION",
    ):
        raise ValueError("Không được đo lại ở vai trò/trạng thái này.")
    try:
        after = transport.read(plan.binding)
        verified = _fresh(after, plan, plan.before) and after.seconds == plan.target_seconds
        verified = verified and after.observed_at >= datetime.fromisoformat(
            doc["execution"]["finished_at"]
        )
        doc["evidence"].append(envelope(after))
        doc["measurement"] = {
            "met": verified,
            "evidence_id": doc["evidence"][-1]["evidence_id"],
            "reason": "Đọc độc lập mới đúng đích/nguồn/thời điểm và mục tiêu."
            if verified
            else "Đo chưa đạt: nguồn cũ, sai đích/checkpoint hoặc giá trị chưa đúng.",
        }
        doc["state"] = "AWAITING_VERIFICATION" if verified else "REWORK"
    except (TimeoutError, ConnectionError):
        doc["measurement"] = {
            "met": False,
            "reason": "Không đọc được nguồn sau; chưa đủ bằng chứng.",
        }
        doc["state"] = "UNKNOWN_OUTCOME"
    except (ValueError, PermissionError):
        doc["measurement"] = {
            "met": False,
            "reason": "Nguồn sau bị từ chối: sai định danh/profile/checkpoint hoặc không hợp lệ.",
        }
        doc["state"] = "REWORK"
    _event(doc, actor, "INDEPENDENT_READ", doc["measurement"]["reason"])


def verify(doc: dict[str, Any], actor: UUID, role: str, note: str) -> None:
    plan = Plan.model_validate(doc["plan"])
    if (
        role != "verifier"
        or actor in (plan.operator, plan.requested_by)
        or str(actor) == (doc.get("approval") or {}).get("actor")
    ):
        raise ValueError("Cần người xác minh độc lập với đề xuất/duyệt/thực hiện.")
    if doc["state"] != "AWAITING_VERIFICATION" or not doc.get("measurement", {}).get("met"):
        raise ValueError("Chưa có phép đo độc lập đạt; không xác minh bằng thông báo công cụ.")
    if len(note.strip()) < 10:
        raise ValueError("Cần nhận xét xác minh có căn cứ.")
    reference = next(
        (e for e in doc["evidence"] if e["evidence_id"] == doc["measurement"]["evidence_id"]), None
    )
    if not reference or digest(reference["payload"]) != reference["sha256"]:
        raise ValueError("Nguồn đo không còn khớp hash.")
    after = Observation.model_validate(reference["payload"])
    if not _fresh(after, plan, plan.before) or after.seconds != plan.target_seconds:
        raise ValueError("Nguồn đo đã cũ hoặc không khớp mục tiêu; đo lại trước xác minh.")
    doc["verification"] = {
        "actor": str(actor),
        "at": datetime.now(UTC).isoformat(),
        "note": note,
        "evidence_id": doc["measurement"]["evidence_id"],
    }
    doc["state"] = "VERIFIED"
    _event(doc, actor, "VERIFY", note)


def recover(doc: dict[str, Any], actor: UUID, transport: Transport) -> None:
    plan = Plan.model_validate(doc["plan"])
    if str(actor) != (doc.get("approval") or {}).get("actor"):
        raise ValueError("Chỉ người duyệt phạm vi phục hồi được yêu cầu phục hồi.")
    approval = doc["approval"]
    if (
        approval.get("plan_hash") != digest(plan)
        or approval.get("scope") != "apply_and_restore_exact_checkpoint"
        or approval.get("expires_at") != plan.expires_at.isoformat()
        or actor in (plan.operator, plan.requested_by)
    ):
        raise ValueError("Sai phê duyệt phục hồi.")
    if doc.get("recovery_result"):
        return
    if doc["state"] not in (
        "VERIFIED",
        "REWORK",
        "FAILED",
        "UNKNOWN_OUTCOME",
        "AWAITING_VERIFICATION",
    ):
        raise ValueError("Chưa có thực thi để phục hồi.")
    doc["recovery_result"] = {"status": "RUNNING", "checkpoint_id": str(plan.binding.checkpoint_id)}
    started = datetime.now(UTC)
    try:
        previous = transport.read(plan.binding)
        if digest(doc["evidence"][-1]["payload"]) != doc["evidence"][-1]["sha256"]:
            raise ValueError("Nguồn phục hồi sai hash.")
        last = Observation.model_validate(doc["evidence"][-1]["payload"])
        if (
            previous.binding != plan.binding
            or not previous.checkpoint_valid
            or previous.source != last.source
            or previous.seconds != last.seconds
            or previous.revision != last.revision
        ):
            raise ValueError("Checkpoint/đích phục hồi không khớp.")
        ok = transport.recover(plan)
        after = transport.read(plan.binding)
        restored = (
            ok
            and _fresh(after, plan, previous)
            and after.observed_at >= started
            and after.seconds == plan.before.seconds
        )
        doc["evidence"].append(envelope(after))
        state = "ROLLED_BACK" if restored else "RECOVERY_FAILED"
    except (TimeoutError, ConnectionError):
        state = "UNKNOWN_OUTCOME"
    except ValueError:
        state = "BLOCKED"
    doc["recovery_result"]["status"] = state
    doc["state"] = state
    _event(
        doc,
        actor,
        "RECOVERY",
        "Chỉ xác nhận phục hồi bằng nguồn mới cùng VM/checkpoint, không suy từ exit code.",
    )


def unavailable() -> dict[str, Any]:
    return {
        "state": "BLOCKED",
        "execution_mode": "LAB",
        "actual_lab_execution": False,
        "reasons": [
            "Thực thi VM thật đang tắt; chưa có transport Windows được nghiệm thu.",
            "Cần VM/snapshot/allowlist/quyền và phê duyệt của người vận hành.",
        ],
        "ac11_status": "BLOCKED",
    }
