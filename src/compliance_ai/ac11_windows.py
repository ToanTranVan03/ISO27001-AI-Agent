"""Fail-closed adapter boundary for a server-supplied Windows port.

No subprocess, network client, credential loading, or real port is registered here.
Tests inject an explicitly labeled port; enablement alone never supplies a port.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Literal, Protocol

from compliance_ai.ac11 import Binding, Contract, Observation, Plan, digest


class DryRun(Contract):
    binding: Binding
    plan_hash: str
    script_sha256: str
    what_if: Literal[True]
    changes_only_timeout: Literal[True]
    target_seconds: int


class WindowsPort(Protocol):
    @property
    def provenance(self) -> Literal["MOCK_TEST_ONLY", "WINRM", "HYPERV_DIRECT"]: ...

    def read_screen_lock(self, binding: Binding) -> Observation: ...

    def what_if(self, plan: Plan) -> DryRun: ...

    def set_timeout(self, plan: Plan) -> bool: ...

    def restore_checkpoint(self, binding: Binding) -> bool: ...


class WindowsTransport:
    """Fixed typed operations; no default real port."""

    def __init__(
        self,
        binding: Binding,
        script_sha256: str,
        *,
        port: WindowsPort | None = None,
        enabled: bool = False,
    ):
        self.binding = binding
        self.script_sha256 = script_sha256
        self.port = port
        self.enabled = enabled
        self.provenance: str = port.provenance if port else "UNAVAILABLE"
        self.events: list[dict[str, object]] = []

    def _port(self, binding: Binding) -> WindowsPort:
        if not self.enabled or self.port is None:
            raise PermissionError("BLOCKED: chưa có port Windows được duyệt; không fallback mock.")
        if binding != self.binding:
            raise ValueError("Sai allowlist doanh nghiệp/đợt/VM/checkpoint/user SID.")
        return self.port

    def read(self, binding: Binding) -> Observation:
        port = self._port(binding)
        observation = Observation.model_validate(port.read_screen_lock(binding).model_dump())
        self.events.append(
            {
                "operation": "read_screen_lock",
                "binding_matches": observation.binding == self.binding,
                "checkpoint_valid": observation.checkpoint_valid,
                "source": observation.source,
                "observed_at": observation.observed_at.isoformat(),
            }
        )
        if (
            observation.binding != self.binding
            or not observation.checkpoint_valid
            or observation.source != self.provenance
            or not timedelta(0)
            <= datetime.now(UTC) - observation.observed_at
            <= timedelta(minutes=5)
        ):
            raise ValueError("Nguồn Windows/checkpoint/identity/provenance/giờ không hợp lệ.")
        return observation

    def _plan(self, plan: Plan) -> WindowsPort:
        port = self._port(plan.binding)
        if plan.script_sha256 != self.script_sha256 or datetime.now(UTC) >= plan.expires_at:
            raise ValueError("Script hoặc thời hạn kế hoạch không khớp registry.")
        return port

    def apply(self, plan: Plan) -> bool:
        port = self._plan(plan)
        before = self.read(plan.binding)
        if before.seconds != plan.before.seconds or before.revision != plan.before.revision:
            raise ValueError("Baseline thay đổi trước WhatIf; không thực thi.")
        preview = DryRun.model_validate(port.what_if(plan).model_dump())
        self.events.append(
            {
                "operation": "what_if",
                "plan_hash": preview.plan_hash,
                "script_sha256": preview.script_sha256,
                "target_seconds": preview.target_seconds,
                "what_if": preview.what_if,
                "changes_only_timeout": preview.changes_only_timeout,
                "accepted": (
                    preview.binding == plan.binding
                    and preview.plan_hash == digest(plan)
                    and preview.script_sha256 == self.script_sha256
                    and preview.target_seconds == plan.target_seconds
                ),
            }
        )
        if (
            preview.binding != plan.binding
            or preview.plan_hash != digest(plan)
            or preview.script_sha256 != self.script_sha256
            or preview.target_seconds != plan.target_seconds
        ):
            raise ValueError("WhatIf không khớp đúng delta/hash/đích đã duyệt.")
        # Re-read after dry-run: do not overwrite a concurrent administrator change.
        current = self.read(plan.binding)
        if current.seconds != before.seconds or current.revision != before.revision:
            raise ValueError("Baseline đổi trong lúc WhatIf; cần kế hoạch mới.")
        self._plan(plan)  # Recheck expiry after WhatIf, immediately before dispatch.
        self.events.append({"operation": "set_timeout", "plan_hash": digest(plan)})
        return port.set_timeout(plan)

    def recover(self, plan: Plan) -> bool:
        port = self._plan(plan)
        self.read(plan.binding)  # The VM/checkpoint/user still must match.
        self.events.append(
            {
                "operation": "restore_checkpoint",
                "vm_id": str(plan.binding.vm_id),
                "checkpoint_id": str(plan.binding.checkpoint_id),
            }
        )
        if port.provenance == "HYPERV_DIRECT":
            from compliance_ai.ac11_direct import DirectPort

            if not isinstance(port, DirectPort):
                raise ValueError("Sai port.")
            port.authorize_restore(plan)
        elif port.provenance == "WINRM":
            from compliance_ai.ac11_vmware_winrm import VmwareWinrmPort

            if not isinstance(port, VmwareWinrmPort):
                raise ValueError("Sai port VMware/WinRM.")
            port.authorize_restore(plan)
        return port.restore_checkpoint(plan.binding)
