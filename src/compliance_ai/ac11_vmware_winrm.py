"""Controlled VMware Workstation (vmrun.exe) + WinRM (pywinrm) transport for AC11.

Disabled by default (fail-closed). Requires explicit server-side environment grants:
- LAB_ENABLED=true
- EXECUTION_MODE=LAB
- ISO_AC11_TRANSPORT=WINRM
- ISO_AC11_VMWARE_TARGET=<JSON VmwareWinrmTarget allowlist>
- WinRM credentials supplied strictly via environment variables (never hardcoded or logged).
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import subprocess
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from pydantic import AwareDatetime, Field, StrictBool, field_validator

from compliance_ai.ac11 import Binding, Contract, Observation, Plan, digest
from compliance_ai.ac11_windows import DryRun
from compliance_ai.lab import _is_isolated_host, locate_vmrun

DRIVER = "WINRM"
SCRIPT = Path(__file__).resolve().parents[2] / "lab/Set-ScreenLockTimeout.ps1"
READ_SCRIPT = Path(__file__).resolve().parents[2] / "lab/Read-ScreenLock.ps1"
ALLOWED_OPERATIONS = frozenset({"read", "what_if", "apply", "restore"})


class VmwareWinrmTarget(Contract):
    """Strict allowlist grant for a single disposable VMware Windows VM over WinRM."""

    binding: Binding
    vmx_path: str = Field(min_length=5, max_length=400)
    snapshot_name: str = Field(min_length=1, max_length=160)
    computer: str = Field(pattern=r"^[A-Za-z0-9-]{1,15}$")
    user: str = Field(pattern=r"^[A-Za-z0-9_.-]{1,32}$")
    winrm_host: str = Field(pattern=r"^[A-Za-z0-9._:-]{1,100}$")
    winrm_port: int = Field(default=5985, ge=1, le=65535)
    winrm_transport: Literal["ntlm", "basic", "credssp", "kerberos"] = "ntlm"
    winrm_user_env: str = Field(default="LAB_WINRM_USER", pattern=r"^[A-Z0-9_]{3,64}$")
    winrm_password_env: str = Field(default="LAB_WINRM_PASSWORD", pattern=r"^[A-Z0-9_]{3,64}$")
    approval_ticket: str = Field(min_length=3, max_length=120)
    valid_until: AwareDatetime
    script_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    disposable: StrictBool
    recovery_authorized: StrictBool
    auto_rollback_on_mismatch: StrictBool = False

    @field_validator("winrm_host")
    @classmethod
    def _validate_isolated_host(cls, value: str) -> str:
        if not _is_isolated_host(value):
            raise ValueError(
                "winrm_host chỉ chấp nhận địa chỉ mạng lab cô lập (RFC1918/loopback/link-local)."
            )
        return value

    def check(self, now: datetime | None = None) -> None:
        """Fail-closed validation of allowlist, expiry, SID, snapshot path, and pinned script."""
        if not self.disposable or not self.recovery_authorized:
            raise ValueError("Chỉ cho phép VM dùng thử và đã duyệt quyền phục hồi snapshot.")
        if (now or datetime.now(UTC)) >= self.valid_until:
            raise ValueError("Giấy phép lab VMware/WinRM đã hết hạn.")
        if not self.binding.profile_id or self.binding.vm_id == self.binding.checkpoint_id:
            raise ValueError("Thiếu profile_id hoặc trùng vm_id với checkpoint_id.")
        if int(self.binding.user_sid.rsplit("-", 1)[1]) < 1000:
            raise ValueError("Không cho phép tài khoản tích hợp/hệ thống (RID < 1000).")
        if not self.vmx_path.strip().lower().endswith(".vmx"):
            raise ValueError("vmx_path phải trỏ tới tệp cấu hình máy ảo .vmx hợp lệ.")
        if not self.approval_ticket.strip():
            raise ValueError("Thiếu mã phiếu phê duyệt (approval_ticket).")
        if not SCRIPT.is_file():
            raise ValueError("Không tìm thấy script khóa màn hình đã khóa.")
        if hashlib.sha256(SCRIPT.read_bytes()).hexdigest() != self.script_sha256:
            raise ValueError("Hash script Set-ScreenLockTimeout.ps1 đã đổi; từ chối chạy.")


def configured_vmware_winrm() -> VmwareWinrmTarget:
    """Load server-side VMware + WinRM allowlist; fails closed unless explicitly enabled."""
    if (
        os.getenv("LAB_ENABLED") != "true"
        or os.getenv("EXECUTION_MODE") != "LAB"
        or os.getenv("ISO_AC11_TRANSPORT") != DRIVER
        or os.getenv("ISO_ISOLATED_TEST") == "1"
    ):
        raise ValueError("Transport VMware/WinRM đang tắt theo mặc định fail-closed.")
    raw = os.getenv("ISO_AC11_VMWARE_TARGET")
    if not raw:
        raise ValueError("Thiếu biến môi trường ISO_AC11_VMWARE_TARGET.")
    target = VmwareWinrmTarget.model_validate_json(raw)
    target.check()
    if not os.getenv(target.winrm_user_env) or not os.getenv(target.winrm_password_env):
        raise ValueError(
            f"Thiếu thông tin đăng nhập WinRM trong biến môi trường "
            f"{target.winrm_user_env}/{target.winrm_password_env}."
        )
    return target


def _ps_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _build_read_ps(computer: str, user: str) -> str:
    """Parameterized read-only PowerShell script returning current HKCU screen-lock state."""
    return (
        "$ErrorActionPreference = 'Stop'; "
        f"$allowedComputer = {_ps_quote(computer)}; "
        f"$allowedUser = {_ps_quote(user)}; "
        "if ($env:COMPUTERNAME -ine $allowedComputer -or $env:USERNAME -ine $allowedUser) { "
        "throw 'Target computer or test user does not match the allowlist.' }; "
        "$sid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value; "
        "$profile = Split-Path -Leaf $env:USERPROFILE; "
        "$cfg = Get-ItemProperty -LiteralPath 'HKCU:\\Control Panel\\Desktop'; "
        "[pscustomobject]@{ "
        "op='read'; computer=$env:COMPUTERNAME; user=$env:USERNAME; sid=$sid; profile=$profile; "
        "seconds=[int]$cfg.ScreenSaveTimeOut; active=[string]$cfg.ScreenSaveActive; "
        "secure=[string]$cfg.ScreenSaverIsSecure; "
        "observed_at=[DateTimeOffset]::UtcNow.ToString('o') "
        "} | ConvertTo-Json -Compress"
    )


def _build_set_ps(
    computer: str,
    user: str,
    seconds: int,
    expected_previous: int,
    snapshot_name: str,
    *,
    what_if: bool,
) -> str:
    """Parameterized PowerShell matching lab/Set-ScreenLockTimeout.ps1 invariants."""
    if not (60 <= seconds <= 900) or not (60 <= expected_previous <= 900):
        raise ValueError("Giá trị timeout nằm ngoài phạm vi hợp lệ 60-900 giây.")
    if seconds >= expected_previous:
        raise ValueError("Chỉ cho phép siết chặt timeout so với baseline hiện tại.")
    what_if_flag = "$true" if what_if else "$false"
    approved_flag = "$false" if what_if else "$true"
    op_name = "what_if" if what_if else "apply"
    return (
        "$ErrorActionPreference = 'Stop'; "
        f"$allowedComputer = {_ps_quote(computer)}; "
        f"$allowedUser = {_ps_quote(user)}; "
        f"$seconds = {seconds}; "
        f"$expected = {expected_previous}; "
        f"$snapshotRef = {_ps_quote(snapshot_name)}; "
        f"$whatIf = {what_if_flag}; "
        f"$approved = {approved_flag}; "
        "if ($env:COMPUTERNAME -ine $allowedComputer -or $env:USERNAME -ine $allowedUser) { "
        "throw 'Target computer or test user does not match the allowlist.' }; "
        "$sid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value; "
        "$profile = Split-Path -Leaf $env:USERPROFILE; "
        "$path = 'HKCU:\\Control Panel\\Desktop'; "
        "$watched = Get-ItemProperty -LiteralPath $path; "
        "if ([string]$watched.ScreenSaveTimeOut -ne [string]$expected -or "
        "[string]$watched.ScreenSaveActive -ne '1' -or "
        "[string]$watched.ScreenSaverIsSecure -ne '1') { "
        "throw 'Baseline changed or secure screen saver is not enabled. Recheck the VM.' }; "
        "if (-not $whatIf -and -not $approved) { "
        "throw 'Explicit operator approval is required.' }; "
        "$changed = $false; "
        "if (-not $whatIf) { "
        "Set-ItemProperty -LiteralPath $path -Name ScreenSaveTimeOut -Value ([string]$seconds); "
        "$changed = $true "
        "}; "
        "$after = Get-ItemProperty -LiteralPath $path; "
        "[pscustomobject]@{ "
        f"op='{op_name}'; computer=$env:COMPUTERNAME; user=$env:USERNAME; "
        "sid=$sid; profile=$profile; "
        "seconds=[int]$after.ScreenSaveTimeOut; active=[string]$after.ScreenSaveActive; "
        "secure=[string]$after.ScreenSaverIsSecure; changed=$changed; snapshot=$snapshotRef; "
        "observed_at=[DateTimeOffset]::UtcNow.ToString('o') "
        "} | ConvertTo-Json -Compress"
    )


def _default_winrm_session(
    endpoint: str, user: str, password: str, transport: str
) -> Any:
    winrm = importlib.import_module("winrm")
    return winrm.Session(endpoint, auth=(user, password), transport=transport)


class VmwareWinrmPort:
    """WindowsPort implementation over VMware Workstation (vmrun.exe) + WinRM (pywinrm)."""

    provenance: Literal["WINRM"] = "WINRM"

    def __init__(
        self,
        target: VmwareWinrmTarget,
        snapshot: dict[str, Any] | None = None,
        *,
        vmrun_path: Path | None = None,
        vmrun_runner: Callable[..., Any] | None = None,
        winrm_session_factory: Callable[..., Any] | None = None,
    ) -> None:
        target.check()
        self.target = target
        snap = snapshot or {}
        self.revision = int(snap.get("revision", 1))
        self.last: int | None = snap.get("last")
        self.preview: str | None = None
        self.authorized_restore: str | None = None
        self.last_rollback_triggered: bool = False
        self._vmrun_path = vmrun_path
        self._vmrun_runner = vmrun_runner or subprocess.run
        self._winrm_session_factory = winrm_session_factory or _default_winrm_session

    def _resolve_vmrun(self) -> Path:
        exe = self._vmrun_path or locate_vmrun()
        if exe is None:
            raise ValueError("Không tìm thấy VMware Workstation vmrun.exe trên máy host.")
        return exe

    def _run_vmrun(self, *args: str, timeout: int = 30) -> Any:
        exe = self._resolve_vmrun()
        argv = [str(exe), *args]
        try:
            proc = self._vmrun_runner(
                argv,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError("vmrun.exe quá thời gian chờ.") from exc
        except OSError as exc:
            raise ConnectionError(f"Không gọi được vmrun.exe: {exc}") from exc
        return proc

    def _verify_snapshot_exists(self) -> list[str]:
        proc = self._run_vmrun("listSnapshots", self.target.vmx_path, timeout=20)
        if getattr(proc, "returncode", 1) != 0:
            raise ValueError("Không thể kiểm tra danh sách snapshot VMware bằng vmrun.")
        stdout = getattr(proc, "stdout", "") or ""
        if isinstance(stdout, bytes):
            stdout = stdout.decode("utf-8", errors="replace")
        snapshots = [
            line.strip()
            for line in stdout.splitlines()
            if line.strip() and not line.strip().lower().startswith("total snapshots")
        ]
        if self.target.snapshot_name not in snapshots:
            raise ValueError(
                f"Không tìm thấy snapshot bảo vệ '{self.target.snapshot_name}' trên VMware."
            )
        return snapshots

    def _revert_snapshot_raw(self) -> bool:
        self._verify_snapshot_exists()
        proc = self._run_vmrun(
            "revertToSnapshot",
            self.target.vmx_path,
            self.target.snapshot_name,
            timeout=60,
        )
        if getattr(proc, "returncode", 1) != 0:
            raise ConnectionError(
                "vmrun revertToSnapshot thất bại; giữ trạng thái lỗi để kiểm tra."
            )
        return True

    def _credentials(self) -> tuple[str, str]:
        user = os.getenv(self.target.winrm_user_env)
        password = os.getenv(self.target.winrm_password_env)
        if not user or not password:
            raise PermissionError(
                f"Thiếu biến môi trường WinRM ({self.target.winrm_user_env}/"
                f"{self.target.winrm_password_env}); từ chối kết nối."
            )
        return user, password

    def _invoke_winrm(self, ps_script: str, expected_op: str) -> dict[str, Any]:
        if expected_op not in ALLOWED_OPERATIONS:
            raise ValueError("Thao tác không thuộc danh sách được phép.")
        user, password = self._credentials()
        endpoint = f"http://{self.target.winrm_host}:{self.target.winrm_port}/wsman"
        try:
            session = self._winrm_session_factory(
                endpoint, user, password, self.target.winrm_transport
            )
            result = session.run_ps(ps_script)
        except TimeoutError:
            raise
        except Exception as exc:
            raise ConnectionError(f"Lỗi kết nối WinRM tới {self.target.winrm_host}: {exc}") from exc

        status_code = getattr(result, "status_code", 1)
        if status_code != 0:
            raise ConnectionError(f"WinRM PowerShell trả mã lỗi {status_code}.")
        raw_out = getattr(result, "std_out", b"")
        if isinstance(raw_out, bytes):
            raw_out = raw_out.decode("utf-8", errors="replace")
        try:
            receipt = json.loads(raw_out)
        except json.JSONDecodeError as exc:
            raise ConnectionError("Phản hồi WinRM không phải JSON hợp lệ.") from exc

        if not isinstance(receipt, dict):
            raise ConnectionError("Phản hồi WinRM sai cấu trúc đối tượng.")
        binding = self.target.binding
        if (
            receipt.get("op") != expected_op
            or str(receipt.get("computer", "")).casefold() != self.target.computer.casefold()
            or str(receipt.get("user", "")).casefold() != self.target.user.casefold()
            or receipt.get("sid") != binding.user_sid
            or receipt.get("profile") != binding.profile_id
            or str(receipt.get("active", "1")) != "1"
            or str(receipt.get("secure", "1")) != "1"
            or type(receipt.get("seconds")) is not int
            or not 60 <= receipt["seconds"] <= 900
        ):
            raise ConnectionError("Biên nhận WinRM không khớp máy/tài khoản/SID/profile/cấu hình.")
        return receipt

    def read_screen_lock(self, binding: Binding) -> Observation:
        self.target.check()
        if binding != self.target.binding:
            raise ValueError("Định danh VM/người dùng không khớp allowlist VMware/WinRM.")
        self._verify_snapshot_exists()
        receipt = self._invoke_winrm(
            _build_read_ps(self.target.computer, self.target.user),
            expected_op="read",
        )
        seconds = receipt["seconds"]
        if self.last is not None and self.last != seconds:
            self.revision += 1
        self.last = seconds
        return Observation(
            binding=binding,
            observed_at=datetime.now(UTC),
            seconds=seconds,
            checkpoint_valid=True,
            source="WINRM",
            revision=self.revision,
        )

    def what_if(self, plan: Plan) -> DryRun:
        self.target.check()
        if plan.binding != self.target.binding or plan.script_sha256 != self.target.script_sha256:
            raise ValueError("Kế hoạch không khớp đích hoặc hash script VMware/WinRM.")
        self._verify_snapshot_exists()
        receipt = self._invoke_winrm(
            _build_set_ps(
                self.target.computer,
                self.target.user,
                plan.target_seconds,
                plan.before.seconds,
                self.target.snapshot_name,
                what_if=True,
            ),
            expected_op="what_if",
        )
        if receipt.get("changed") is True or receipt["seconds"] != plan.before.seconds:
            raise ValueError(
                "Bước WhatIf làm thay đổi trạng thái hoặc lệch baseline trước khi ghi."
            )
        self.preview = digest(plan)
        return DryRun(
            binding=plan.binding,
            plan_hash=self.preview,
            script_sha256=plan.script_sha256,
            what_if=True,
            changes_only_timeout=True,
            target_seconds=plan.target_seconds,
        )

    def set_timeout(self, plan: Plan) -> bool:
        self.target.check()
        if plan.binding != self.target.binding or plan.script_sha256 != self.target.script_sha256:
            raise ValueError("Kế hoạch không khớp đích hoặc hash script VMware/WinRM.")
        if self.preview != digest(plan):
            raise ValueError("Bắt buộc chạy bước dry-run (-WhatIf) khớp kế hoạch trước khi ghi.")
        self._verify_snapshot_exists()
        self.preview = None
        self.last_rollback_triggered = False

        self._invoke_winrm(
            _build_set_ps(
                self.target.computer,
                self.target.user,
                plan.target_seconds,
                plan.before.seconds,
                self.target.snapshot_name,
                what_if=False,
            ),
            expected_op="apply",
        )
        # Independent post-write read via read-only PowerShell over WinRM.
        post_read = self._invoke_winrm(
            _build_read_ps(self.target.computer, self.target.user),
            expected_op="read",
        )
        if post_read["seconds"] != plan.target_seconds:
            if self.target.auto_rollback_on_mismatch:
                self._revert_snapshot_raw()
                self.last_rollback_triggered = True
            return False
        return True

    def authorize_restore(self, plan: Plan) -> None:
        self.target.check()
        if plan.binding != self.target.binding or plan.script_sha256 != self.target.script_sha256:
            raise ValueError("Sai đích hoặc hash script khi cấp quyền phục hồi VMware.")
        self.authorized_restore = digest(plan)

    def restore_checkpoint(self, binding: Binding) -> bool:
        self.target.check()
        if binding != self.target.binding or not self.authorized_restore:
            raise ValueError("Thiếu phê duyệt phục hồi đúng kế hoạch hoặc sai đích VMware.")
        self.authorized_restore = None
        return self._revert_snapshot_raw()

    def snapshot(self) -> dict[str, Any]:
        return {"revision": self.revision, "last": self.last}
