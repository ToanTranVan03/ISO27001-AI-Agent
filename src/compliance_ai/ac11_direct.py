"""Opt-in PowerShell Direct port for one disconnected disposable Hyper-V client."""

import hashlib
import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import AwareDatetime, Field, StrictBool

from compliance_ai.ac11 import Binding, Contract, Observation, Plan, digest
from compliance_ai.ac11_windows import DryRun

SCRIPT = Path(__file__).resolve().parents[2] / "lab/Invoke-Ac11Direct.ps1"
DRIVER = "HYPERV_DIRECT"


class Target(Contract):
    binding: Binding
    vm_name: str = Field(pattern=r"^AC11-[A-Za-z0-9-]{1,40}$")
    computer: str = Field(pattern=r"^[A-Za-z0-9-]{1,15}$")
    user: str = Field(pattern=r"^ac11_[A-Za-z0-9]{1,15}$")
    valid_until: AwareDatetime
    script_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    disposable: StrictBool
    recovery_authorized: StrictBool

    def check(self) -> None:
        if (
            not self.disposable
            or not self.recovery_authorized
            or self.valid_until <= datetime.now(UTC)
            or not self.binding.profile_id
            or int(self.binding.user_sid.split("-")[-1]) < 1000
            or self.binding.vm_id == self.binding.checkpoint_id
            or hashlib.sha256(SCRIPT.read_bytes()).hexdigest() != self.script_sha256
        ):
            raise ValueError("BLOCKED: phạm vi, thời hạn, tài khoản hoặc hash không hợp lệ.")


def configured() -> Target:
    if (
        os.name != "nt"
        or os.getenv("LAB_ENABLED") != "true"
        or os.getenv("EXECUTION_MODE") != "LAB"
        or os.getenv("ISO_AC11_TRANSPORT") != DRIVER
        or os.getenv("ISO_ISOLATED_TEST") == "1"
        or not Path(os.getenv("ISO_AC11_GUEST_CREDENTIAL", "")).is_file()
    ):
        raise ValueError("BLOCKED: chưa cấp môi trường Hyper-V cục bộ.")
    target = Target.model_validate_json(os.environ["ISO_AC11_DIRECT_TARGET"])
    target.check()
    return target


class DirectPort:
    provenance: Literal["HYPERV_DIRECT"] = "HYPERV_DIRECT"

    def __init__(self, target: Target, snapshot: dict):
        self.target = target
        self.revision = int(snapshot.get("revision", 1))
        self.last = snapshot.get("seconds")
        self.preview: str | None = None
        self.plan: Plan | None = None

    def snapshot(self) -> dict:
        return {"revision": self.revision, "seconds": self.last}

    def _invoke(self, op: str, plan: Plan | None = None) -> int:
        t = self.target
        try:
            current = configured()
        except (OSError, KeyError, ValueError):
            raise ValueError("Cấu hình lab không còn hợp lệ.") from None
        if current != t or op not in {"read", "preview", "apply", "restore"}:
            raise ValueError("Đích lab đã đổi.")
        payload: dict[str, object] = dict(
            op=op,
            binding=t.binding.model_dump(mode="json"),
            computer=t.computer,
            user=t.user,
            vm_name=t.vm_name,
        )
        if op != "read":
            if (
                not plan
                or plan.binding != t.binding
                or plan.target_seconds != 300
                or plan.script_sha256 != t.script_sha256
                or plan.before.source != DRIVER
                or plan.expires_at <= datetime.now(UTC)
            ):
                raise ValueError("Sai kế hoạch lab.")
            payload.update(
                before=plan.before.seconds,
                target=300,
                until=min(plan.expires_at, t.valid_until).isoformat(),
            )
        shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        try:
            result = subprocess.run(
                [str(shell), "-NoProfile", "-NonInteractive", "-File", str(SCRIPT)],
                input=json.dumps(payload).encode("ascii"),
                capture_output=True,
                check=True,
                timeout=90,
            )
            row = json.loads(result.stdout.strip().splitlines()[-1])
            if (
                not isinstance(row, dict)
                or row.get("op") != op
                or row.get("vm") != str(t.binding.vm_id)
                or row.get("checkpoint") != str(t.binding.checkpoint_id)
                or row.get("sid") != t.binding.user_sid
                or str(row.get("profile")).lower() != str(t.binding.profile_id).lower()
                or str(row.get("user")).lower() != t.user.lower()
                or str(row.get("computer")).lower() != t.computer.lower()
                or type(row.get("seconds")) is not int
                or not 60 <= row["seconds"] <= 900
            ):
                raise ValueError
            return int(row["seconds"])
        except (OSError, subprocess.SubprocessError, ValueError, IndexError):
            raise ConnectionError("Không xác nhận được phản hồi Hyper-V. Không chạy lặp.") from None

    def read_screen_lock(self, binding: Binding) -> Observation:
        if binding != self.target.binding:
            raise ValueError("Sai đích.")
        seconds = self._invoke("read")
        if self.last is not None and self.last != seconds:
            self.revision += 1
        self.last = seconds
        return Observation(
            binding=binding,
            seconds=seconds,
            observed_at=datetime.now(UTC),
            revision=self.revision,
            checkpoint_valid=True,
            source="HYPERV_DIRECT",
        )

    def what_if(self, plan: Plan) -> DryRun:
        if self._invoke("preview", plan) != plan.before.seconds:
            raise ValueError("Baseline đã đổi.")
        self.preview = digest(plan)
        return DryRun(
            binding=plan.binding,
            plan_hash=self.preview,
            script_sha256=plan.script_sha256,
            what_if=True,
            changes_only_timeout=True,
            target_seconds=300,
        )

    def set_timeout(self, plan: Plan) -> bool:
        if self.preview != digest(plan):
            raise ValueError("Thiếu WhatIf.")
        self.preview = None
        return self._invoke("apply", plan) == plan.before.seconds

    def authorize_restore(self, plan: Plan) -> None:
        self.plan = plan

    def restore_checkpoint(self, binding: Binding) -> bool:
        plan, self.plan = self.plan, None
        if not plan or plan.binding != binding or self.last != plan.target_seconds:
            raise ValueError("Không phục hồi khi chưa đo đúng thay đổi.")
        return self._invoke("restore", plan) == plan.target_seconds
