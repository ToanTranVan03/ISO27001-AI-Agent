"""Disposable Windows VM lab configuration, allowlist validation, and read-only preflight.

Supports VMware Workstation (`vmrun.exe`), WinRM (`pywinrm`, default port 5985),
and Hyper-V (`Get-VM`) with strict fail-closed safety boundaries:
- `enabled` defaults to False (SIMULATION / CONFIG_CHECK only).
- Credentials are read strictly from environment variables (never hardcoded or logged).
- Public routable IP addresses are rejected; isolated lab targets only.
- Read-only checks never modify VM configuration.
"""

from __future__ import annotations

import importlib
import ipaddress
import json
import os
import shutil
import socket
import subprocess
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

DEFAULT_VMRUN_PATHS = (
    Path(r"C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe"),
    Path(r"C:\Program Files\VMware\VMware Workstation\vmrun.exe"),
)

DEFAULT_REQUIRED_PREREQUISITES = [
    "VM Windows cô lập dùng cho thử nghiệm",
    "Chủ lab duyệt allowlist, snapshot và tài khoản giới hạn",
    "Thu bằng chứng nguồn trước và sau thao tác được duyệt",
]


def _is_isolated_host(host: str) -> bool:
    """Allow local hostnames or private/loopback/link-local IP addresses only."""
    cleaned = host.strip()
    if not cleaned:
        return False
    try:
        addr = ipaddress.ip_address(cleaned)
    except ValueError:
        # Hostname (not an IP literal): disallow public FQDN with suspicious schemes/spaces.
        return cleaned.casefold() == "localhost"
    return addr.is_private or addr.is_loopback or addr.is_link_local


class Target(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{1,50}$")
    hostname: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9.-]{1,100}$")
    snapshot: str = Field(min_length=1, max_length=160)
    provider: Literal["vmware", "hyperv", "winrm_only"] = "vmware"
    vmx_path: str | None = Field(default=None, min_length=5, max_length=400)
    winrm_host: str | None = Field(default=None, pattern=r"^[A-Za-z0-9._:-]{1,100}$")
    winrm_port: int = Field(default=5985, ge=1, le=65535)
    winrm_transport: Literal["ntlm", "basic", "credssp", "kerberos"] = "ntlm"
    winrm_user_env: str = Field(default="LAB_WINRM_USER", pattern=r"^[A-Z0-9_]{3,64}$")
    winrm_password_env: str = Field(default="LAB_WINRM_PASSWORD", pattern=r"^[A-Z0-9_]{3,64}$")
    allowed_user: str = Field(default="lab-test-user", pattern=r"^[A-Za-z0-9_.-]{1,32}$")
    approval_ticket: str | None = Field(default=None, min_length=3, max_length=120)

    @field_validator("winrm_host")
    @classmethod
    def _validate_isolated_winrm_host(cls, value: str | None) -> str | None:
        if value is not None and not _is_isolated_host(value):
            raise ValueError(
                "winrm_host chỉ chấp nhận địa chỉ IP cục bộ/riêng tư (RFC1918/loopback) "
                "hoặc hostname trong mạng lab cô lập."
            )
        return value


class LabConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    enabled: bool = False
    network: Literal["isolated"]
    targets: list[Target] = Field(max_length=10)


def locate_vmrun(explicit: str | None = None) -> Path | None:
    """Locate VMware Workstation `vmrun.exe` without modifying host state."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    env_path = os.getenv("VMWARE_VMRUN_PATH")
    if env_path:
        candidates.append(Path(env_path))
    which_path = shutil.which("vmrun")
    if which_path:
        candidates.append(Path(which_path))
    candidates.extend(DEFAULT_VMRUN_PATHS)
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def probe_vmware(target: Target, *, vmrun_path: Path | None = None) -> dict[str, Any]:
    """Read-only check of VMware Workstation running VMs and configured snapshot."""
    executable = vmrun_path or locate_vmrun()
    if executable is None:
        return {
            "provider": "vmware",
            "available": False,
            "vm_running": False,
            "snapshot_verified": False,
            "running_vms": [],
            "error": "Không tìm thấy VMware Workstation vmrun.exe trên máy host.",
        }

    try:
        list_proc = subprocess.run(
            [str(executable), "list"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except OSError as exc:
        return {
            "provider": "vmware",
            "available": False,
            "vm_running": False,
            "snapshot_verified": False,
            "running_vms": [],
            "error": f"Lỗi gọi vmrun.exe: {exc}",
        }

    if list_proc.returncode != 0:
        return {
            "provider": "vmware",
            "available": True,
            "vmrun_path": str(executable),
            "vm_running": False,
            "snapshot_verified": False,
            "running_vms": [],
            "error": (list_proc.stderr or list_proc.stdout).strip() or "vmrun list thất bại.",
        }

    lines = [line.strip() for line in list_proc.stdout.splitlines() if line.strip()]
    running_vms = [line for line in lines if not line.lower().startswith("total running vms")]
    if not target.vmx_path:
        return {
            "provider": "vmware",
            "available": True,
            "vmrun_path": str(executable),
            "vm_running": False,
            "snapshot_verified": False,
            "running_vms": running_vms,
            "error": "Chưa khai báo vmx_path trong cấu hình allowlist cho target VMware.",
        }

    vmx = Path(target.vmx_path)
    if not vmx.is_file():
        return {
            "provider": "vmware",
            "available": True,
            "vmrun_path": str(executable),
            "vm_running": False,
            "snapshot_verified": False,
            "running_vms": running_vms,
            "error": f"Không tìm thấy tệp VMX: {target.vmx_path}",
        }

    normalized_vmx = str(vmx.resolve()).casefold()
    vm_running = any(str(Path(item).resolve()).casefold() == normalized_vmx for item in running_vms)

    snap_proc = subprocess.run(
        [str(executable), "listSnapshots", str(vmx)],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    snapshots: list[str] = []
    if snap_proc.returncode == 0:
        snapshots = [
            line.strip()
            for line in snap_proc.stdout.splitlines()
            if line.strip() and not line.lower().startswith("total snapshots")
        ]
    snapshot_verified = target.snapshot in snapshots
    return {
        "provider": "vmware",
        "available": True,
        "vmrun_path": str(executable),
        "vmx_path": str(vmx),
        "vm_running": vm_running,
        "snapshot_verified": snapshot_verified,
        "snapshots": snapshots,
        "running_vms": running_vms,
        "error": (
            None
            if vm_running and snapshot_verified
            else (
                "VM chưa bật trong VMware Workstation."
                if not vm_running
                else f"Chưa thấy snapshot khôi phục '{target.snapshot}' trên VM."
            )
        ),
    }


def probe_hyperv(target: Target) -> dict[str, Any]:
    """Read-only check of Hyper-V VM state; handles host permission denial gracefully."""
    try:
        proc = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                f"Get-VM -Name '{target.hostname}' -ErrorAction Stop | "
                "Select-Object Name,State | ConvertTo-Json -Compress",
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except OSError as exc:
        return {
            "provider": "hyperv",
            "available": False,
            "vm_running": False,
            "snapshot_verified": False,
            "error": f"Không chạy được PowerShell Hyper-V: {exc}",
        }

    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        return {
            "provider": "hyperv",
            "available": False,
            "vm_running": False,
            "snapshot_verified": False,
            "error": detail or "Hyper-V từ chối truy vấn Get-VM.",
        }

    try:
        info = json.loads(proc.stdout.strip() or "{}")
    except json.JSONDecodeError:
        info = {}
    state = str(info.get("State", ""))
    return {
        "provider": "hyperv",
        "available": True,
        "vm_running": state.casefold() in {"running", "2"},
        "snapshot_verified": False,
        "error": None if state.casefold() in {"running", "2"} else "VM Hyper-V chưa chạy.",
    }


def _tcp_reachable(host: str, port: int, timeout: float = 2.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _read_screenlock_powershell(target: Target) -> str:
    """Strict allowlisted read-only script matching lab/Read-ScreenLock.ps1."""
    return (
        "$ErrorActionPreference = 'Stop'; "
        f"if ($env:COMPUTERNAME -ine '{target.hostname}' "
        f"-or $env:USERNAME -ine '{target.allowed_user}') {{ "
        "throw 'Target computer or test user does not match the allowlist.'; }}; "
        "$p = Get-ItemProperty -LiteralPath 'HKCU:\\Control Panel\\Desktop'; "
        "[pscustomobject]@{"
        "source='windows_hkcu_screen_saver';"
        "computer=$env:COMPUTERNAME;"
        "user=$env:USERNAME;"
        "observed_at=[DateTimeOffset]::UtcNow.ToString('o');"
        "timeout_seconds=$p.ScreenSaveTimeOut;"
        "screen_saver_active=$p.ScreenSaveActive;"
        "password_protected=$p.ScreenSaverIsSecure"
        "} | ConvertTo-Json -Compress"
    )


def probe_winrm_screenlock(
    target: Target,
    *,
    session_factory: Any | None = None,
    tcp_check: Any | None = None,
) -> dict[str, Any]:
    """Read-only WinRM probe using env-var credentials only (never logs passwords)."""
    username = os.getenv(target.winrm_user_env, "").strip()
    password = os.getenv(target.winrm_password_env, "")
    creds_present = bool(username and password)

    if not target.winrm_host:
        return {
            "configured": False,
            "credentials_present": creds_present,
            "tcp_reachable": False,
            "connected": False,
            "observation": None,
            "error": "Chưa khai báo winrm_host cho target.",
        }

    if not creds_present:
        return {
            "configured": True,
            "host": target.winrm_host,
            "port": target.winrm_port,
            "credentials_present": False,
            "tcp_reachable": False,
            "connected": False,
            "observation": None,
            "error": (
                f"Thiếu biến môi trường {target.winrm_user_env} / {target.winrm_password_env}."
            ),
        }

    checker = tcp_check or _tcp_reachable
    if not checker(target.winrm_host, target.winrm_port):
        return {
            "configured": True,
            "host": target.winrm_host,
            "port": target.winrm_port,
            "credentials_present": True,
            "tcp_reachable": False,
            "connected": False,
            "observation": None,
            "error": (
                f"Không kết nối được cổng WinRM {target.winrm_host}:{target.winrm_port} "
                "(kiểm tra VM đã bật và đã chạy Enable-PSRemoting / WinRM trên mạng cô lập)."
            ),
        }

    if session_factory is None:
        try:
            winrm = importlib.import_module("winrm")
        except ImportError:
            return {
                "configured": True,
                "host": target.winrm_host,
                "port": target.winrm_port,
                "credentials_present": True,
                "tcp_reachable": True,
                "connected": False,
                "observation": None,
                "error": "Thiếu thư viện pywinrm trong môi trường Python.",
            }
        endpoint = f"http://{target.winrm_host}:{target.winrm_port}/wsman"
        session = winrm.Session(
            endpoint,
            auth=(username, password),
            transport=target.winrm_transport,
            read_timeout_sec=15,
            operation_timeout_sec=10,
        )
    else:
        session = session_factory(target, username, password)

    try:
        response = session.run_ps(_read_screenlock_powershell(target))
    except Exception as exc:
        return {
            "configured": True,
            "host": target.winrm_host,
            "port": target.winrm_port,
            "credentials_present": True,
            "tcp_reachable": True,
            "connected": False,
            "observation": None,
            "error": f"Phiên WinRM lỗi: {type(exc).__name__}",
        }

    if getattr(response, "status_code", 1) != 0:
        err_bytes = getattr(response, "std_err", b"")
        err_text = (
            err_bytes.decode("utf-8", errors="replace").strip()
            if isinstance(err_bytes, bytes)
            else str(err_bytes).strip()
        )
        return {
            "configured": True,
            "host": target.winrm_host,
            "port": target.winrm_port,
            "credentials_present": True,
            "tcp_reachable": True,
            "connected": False,
            "observation": None,
            "error": err_text or "Lệnh đọc chỉ đọc Read-ScreenLock thất bại.",
        }

    out_bytes = getattr(response, "std_out", b"")
    out_text = (
        out_bytes.decode("utf-8", errors="replace").strip()
        if isinstance(out_bytes, bytes)
        else str(out_bytes).strip()
    )
    try:
        observation = json.loads(out_text)
    except json.JSONDecodeError:
        return {
            "configured": True,
            "host": target.winrm_host,
            "port": target.winrm_port,
            "credentials_present": True,
            "tcp_reachable": True,
            "connected": False,
            "observation": None,
            "error": "Phản hồi Read-ScreenLock không phải JSON hợp lệ.",
        }

    if (
        str(observation.get("computer", "")).casefold() != target.hostname.casefold()
        or str(observation.get("user", "")).casefold() != target.allowed_user.casefold()
    ):
        return {
            "configured": True,
            "host": target.winrm_host,
            "port": target.winrm_port,
            "credentials_present": True,
            "tcp_reachable": True,
            "connected": False,
            "observation": None,
            "error": "Định danh máy hoặc người dùng trả về không khớp allowlist.",
        }

    return {
        "configured": True,
        "host": target.winrm_host,
        "port": target.winrm_port,
        "credentials_present": True,
        "tcp_reachable": True,
        "connected": True,
        "observation": observation,
        "error": None,
    }


def evaluate_target_preflight(
    target: Target,
    *,
    dry_run: bool,
    vmrun_path: Path | None = None,
    session_factory: Any | None = None,
    tcp_check: Any | None = None,
) -> dict[str, Any]:
    """Run read-only preflight checks for one allowlisted target."""
    if target.provider == "vmware":
        hypervisor = probe_vmware(target, vmrun_path=vmrun_path)
    elif target.provider == "hyperv":
        hypervisor = probe_hyperv(target)
    else:
        hypervisor = {
            "provider": "winrm_only",
            "available": True,
            "vm_running": True,
            "snapshot_verified": False,
            "error": None,
        }

    winrm_result = probe_winrm_screenlock(
        target,
        session_factory=session_factory,
        tcp_check=tcp_check,
    )
    blockers: list[str] = []
    if not hypervisor.get("vm_running"):
        blockers.append(str(hypervisor.get("error") or "VM mục tiêu chưa chạy."))
    if not hypervisor.get("snapshot_verified"):
        blockers.append(f"Chưa xác minh snapshot khôi phục '{target.snapshot}'.")
    if not winrm_result.get("connected"):
        blockers.append(str(winrm_result.get("error") or "Chưa kết nối được WinRM chỉ đọc."))
    if dry_run and not target.approval_ticket:
        blockers.append("Thiếu mã phiếu phê duyệt (approval_ticket) cho chế độ dry-run.")

    return {
        "target_id": target.id,
        "hostname": target.hostname,
        "provider": target.provider,
        "snapshot": target.snapshot,
        "approval_ticket": target.approval_ticket,
        "hypervisor": hypervisor,
        "winrm": winrm_result,
        "ready": len(blockers) == 0,
        "blockers": blockers,
    }


def preview(
    path: Path,
    *,
    dry_run: bool,
    probe: bool = False,
    vmrun_path: Path | None = None,
    session_factory: Any | None = None,
    tcp_check: Any | None = None,
) -> dict[str, object]:
    """Validate lab configuration and optionally perform read-only hypervisor/WinRM preflight."""
    config = LabConfig.model_validate_json(path.read_bytes())
    if len({target.id for target in config.targets}) != len(config.targets):
        raise ValueError("Mã máy trong allowlist phải duy nhất.")

    base: dict[str, object] = {
        "mode": "DRY_RUN" if dry_run else "CONFIG_CHECK",
        "status": "BLOCKED",
        "connected": False,
        "executed": False,
        "targets": [target.id for target in config.targets],
        "required": list(DEFAULT_REQUIRED_PREREQUISITES),
    }
    if not probe and not config.enabled:
        return base

    checks = [
        evaluate_target_preflight(
            target,
            dry_run=dry_run,
            vmrun_path=vmrun_path,
            session_factory=session_factory,
            tcp_check=tcp_check,
        )
        for target in config.targets
    ]
    all_ready = bool(checks) and all(bool(item["ready"]) for item in checks)
    any_connected = any(bool(item["winrm"]["connected"]) for item in checks)

    if not config.enabled:
        status = "BLOCKED"
        missing = ["Cấu hình lab đang tắt (enabled=false theo mặc định an toàn)."]
        for item in checks:
            missing.extend(str(reason) for reason in item["blockers"])
    elif all_ready:
        status = "READY_DRY_RUN" if dry_run else "READY_READ_ONLY"
        missing = []
    else:
        status = "BLOCKED"
        missing = [str(reason) for item in checks for reason in item["blockers"]]

    base.update(
        {
            "enabled": config.enabled,
            "status": status,
            "connected": bool(config.enabled and any_connected),
            "executed": False,
            "checks": checks,
            "missing_prerequisites": missing,
        }
    )
    return base


def _load_lab_config(path_or_config: Path | LabConfig) -> LabConfig:
    if isinstance(path_or_config, LabConfig):
        config = path_or_config
    else:
        config = LabConfig.model_validate_json(path_or_config.read_bytes())
    if len({target.id for target in config.targets}) != len(config.targets):
        raise ValueError("Mã máy trong allowlist phải duy nhất.")
    return config


def _open_winrm_session(
    target: Target,
    *,
    session_factory: Any | None = None,
) -> tuple[Any | None, str | None]:
    username = os.getenv(target.winrm_user_env, "").strip()
    password = os.getenv(target.winrm_password_env, "")
    if not (username and password):
        return (
            None,
            f"Thiếu biến môi trường {target.winrm_user_env} / {target.winrm_password_env}.",
        )
    if session_factory is not None:
        return session_factory(target, username, password), None
    try:
        winrm = importlib.import_module("winrm")
    except ImportError:
        return None, "Thiếu thư viện pywinrm trong môi trường Python."
    endpoint = f"http://{target.winrm_host}:{target.winrm_port}/wsman"
    session = winrm.Session(
        endpoint,
        auth=(username, password),
        transport=target.winrm_transport,
        read_timeout_sec=20,
        operation_timeout_sec=15,
    )
    return session, None


def _set_screenlock_powershell(
    target: Target,
    *,
    seconds: int,
    expected_previous_seconds: int,
    what_if: bool,
    approved: bool,
) -> str:
    """Parameterized PowerShell matching lab/Set-ScreenLockTimeout.ps1 (no raw LLM input)."""
    host = target.hostname.replace("'", "''")
    user = target.allowed_user.replace("'", "''")
    snapshot = target.snapshot.replace("'", "''")
    what_if_lit = "$true" if what_if else "$false"
    approved_lit = "$true" if approved else "$false"
    return (
        "$ErrorActionPreference = 'Stop'\n"
        f"$AllowedComputer = '{host}'\n"
        f"$AllowedUser = '{user}'\n"
        f"$Seconds = {int(seconds)}\n"
        f"$ExpectedPreviousSeconds = {int(expected_previous_seconds)}\n"
        f"$SnapshotReference = '{snapshot}'\n"
        f"$WhatIfMode = {what_if_lit}\n"
        f"$Approved = {approved_lit}\n"
        "if ($env:COMPUTERNAME -ine $AllowedComputer -or $env:USERNAME -ine $AllowedUser) {\n"
        "  throw 'Target computer or test user does not match the allowlist.'\n"
        "}\n"
        "if ($Seconds -lt 60 -or $Seconds -gt 900 -or $Seconds -gt $ExpectedPreviousSeconds) {\n"
        "  throw 'Only tightening timeout within 60..900 seconds is permitted.'\n"
        "}\n"
        "$path = 'HKCU:\\Control Panel\\Desktop'\n"
        "$watched = Get-ItemProperty -LiteralPath $path\n"
        "if ($watched.ScreenSaveTimeOut -ne [string]$ExpectedPreviousSeconds -or\n"
        "    $watched.ScreenSaveActive -ne '1' -or $watched.ScreenSaverIsSecure -ne '1') {\n"
        "  throw 'Baseline changed or secure screen saver is not enabled. Recheck the VM.'\n"
        "}\n"
        "if (-not $WhatIfMode -and -not $Approved) {\n"
        "  throw 'Explicit operator approval is required.'\n"
        "}\n"
        "if (-not $WhatIfMode) {\n"
        "  Set-ItemProperty -LiteralPath $path -Name ScreenSaveTimeOut -Value ([string]$Seconds)\n"
        "}\n"
        "[pscustomobject]@{\n"
        "  computer = $env:COMPUTERNAME\n"
        "  user = $env:USERNAME\n"
        "  what_if = $WhatIfMode\n"
        "  written = (-not $WhatIfMode)\n"
        "  previous_seconds = [string]$ExpectedPreviousSeconds\n"
        "  target_seconds = [string]$Seconds\n"
        "  snapshot = $SnapshotReference\n"
        "} | ConvertTo-Json -Compress\n"
    )


def revert_vmware_snapshot(
    path_or_config: Path | LabConfig,
    *,
    target_id: str,
    approval_ticket: str,
    start_after_revert: bool = False,
    vmrun_path: Path | None = None,
    runner: Any | None = None,
) -> dict[str, Any]:
    """Fail-closed VMware snapshot recovery via `vmrun revertToSnapshot`."""
    config = _load_lab_config(path_or_config)
    ticket = approval_ticket.strip()
    blockers: list[str] = []
    if not config.enabled:
        blockers.append("Cấu hình lab đang tắt (enabled=false theo mặc định an toàn).")
    target = next((item for item in config.targets if item.id == target_id), None)
    if target is None:
        blockers.append(f"Target '{target_id}' không nằm trong allowlist.")
    if len(ticket) < 3:
        blockers.append("Thiếu mã phiếu phê duyệt hợp lệ (approval_ticket >= 3 ký tự).")
    elif target is not None and target.approval_ticket and target.approval_ticket != ticket:
        blockers.append("Mã approval_ticket không khớp phiếu duyệt đã gắn cho target.")

    if target is not None and target.provider != "vmware":
        blockers.append("Chỉ hỗ trợ khôi phục snapshot qua vmrun cho provider 'vmware'.")

    if blockers or target is None:
        return {
            "status": "BLOCKED",
            "reverted": False,
            "target_id": target_id,
            "snapshot": target.snapshot if target else None,
            "approval_ticket": ticket or None,
            "blockers": blockers,
            "error": blockers[0] if blockers else "Không hợp lệ.",
        }

    vmware_state = probe_vmware(target, vmrun_path=vmrun_path)
    if not vmware_state.get("snapshot_verified"):
        msg = str(
            vmware_state.get("error")
            or f"Không xác minh được snapshot khôi phục '{target.snapshot}' trong vmrun."
        )
        return {
            "status": "BLOCKED",
            "reverted": False,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "blockers": [msg],
            "error": msg,
        }

    executable = str(vmware_state.get("vmrun_path") or vmrun_path or locate_vmrun() or "")
    exec_fn = runner or subprocess.run
    try:
        proc = exec_fn(
            [executable, "revertToSnapshot", str(target.vmx_path), target.snapshot],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except OSError as exc:
        return {
            "status": "FAILED",
            "reverted": False,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "blockers": [],
            "error": f"Lỗi gọi vmrun revertToSnapshot: {exc}",
        }

    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip() or "vmrun revertToSnapshot thất bại."
        return {
            "status": "FAILED",
            "reverted": False,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "blockers": [],
            "error": err,
        }

    started = False
    if start_after_revert:
        start_proc = exec_fn(
            [executable, "start", str(target.vmx_path), "nogui"],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        started = start_proc.returncode == 0

    return {
        "status": "REVERTED",
        "reverted": True,
        "started_after_revert": started,
        "target_id": target.id,
        "snapshot": target.snapshot,
        "approval_ticket": ticket,
        "blockers": [],
        "error": None,
    }


def apply_screenlock_timeout(
    path_or_config: Path | LabConfig,
    *,
    target_id: str,
    seconds: int,
    approval_ticket: str,
    what_if: bool = True,
    approved: bool = False,
    auto_rollback: bool = False,
    vmrun_path: Path | None = None,
    session_factory: Any | None = None,
    tcp_check: Any | None = None,
    runner: Any | None = None,
) -> dict[str, Any]:
    """Apply ScreenSaveTimeOut with 6 fail-closed gates, post-write re-read, and rollback."""
    config = _load_lab_config(path_or_config)
    ticket = approval_ticket.strip()
    blockers: list[str] = []

    # Gate 1: lab enabled
    if not config.enabled:
        blockers.append("Cấu hình lab đang tắt (enabled=false theo mặc định an toàn).")

    # Gate 2: allowlist + valid seconds bounds
    target = next((item for item in config.targets if item.id == target_id), None)
    if target is None:
        blockers.append(f"Target '{target_id}' không nằm trong allowlist.")
    if not (60 <= int(seconds) <= 900):
        blockers.append("Tham số seconds phải nằm trong khoảng 60..900 giây.")

    # Gate 3: approval ticket + explicit operator approval for real writes
    if len(ticket) < 3:
        blockers.append("Thiếu mã phiếu phê duyệt hợp lệ (approval_ticket >= 3 ký tự).")
    elif target is not None and target.approval_ticket and target.approval_ticket != ticket:
        blockers.append("Mã approval_ticket không khớp phiếu duyệt đã gắn cho target.")
    if not what_if and not approved:
        blockers.append("Thao tác ghi thật bắt buộc có cờ xác nhận phê duyệt (approved=True).")

    if blockers or target is None:
        return {
            "status": "BLOCKED",
            "mode": "DRY_RUN" if what_if else "EXECUTE",
            "what_if": what_if,
            "executed": False,
            "verified": False,
            "target_id": target_id,
            "approval_ticket": ticket or None,
            "blockers": blockers,
            "before_observation": None,
            "after_observation": None,
            "rollback": None,
        }

    # Gate 4: hypervisor running + snapshot verified + fresh pre-write WinRM read
    preflight = evaluate_target_preflight(
        target,
        dry_run=True,
        vmrun_path=vmrun_path,
        session_factory=session_factory,
        tcp_check=tcp_check,
    )
    pre_blockers = list(preflight.get("blockers") or [])
    if pre_blockers:
        return {
            "status": "BLOCKED",
            "mode": "DRY_RUN" if what_if else "EXECUTE",
            "what_if": what_if,
            "executed": False,
            "verified": False,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "blockers": pre_blockers,
            "before_observation": preflight.get("winrm", {}).get("observation"),
            "after_observation": None,
            "rollback": None,
        }

    # Gate 5: baseline screen saver active/secure + monotonic tightening only
    before_obs = preflight["winrm"]["observation"]
    try:
        current_seconds = int(str(before_obs.get("timeout_seconds", "")).strip())
    except ValueError:
        current_seconds = -1
    if (
        str(before_obs.get("screen_saver_active")) != "1"
        or str(before_obs.get("password_protected")) != "1"
        or not (60 <= current_seconds <= 900)
    ):
        msg = "Trạng thái nền ScreenSaver không hợp lệ hoặc chưa bật bảo vệ mật khẩu."
        return {
            "status": "BLOCKED",
            "mode": "DRY_RUN" if what_if else "EXECUTE",
            "what_if": what_if,
            "executed": False,
            "verified": False,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "blockers": [msg],
            "before_observation": before_obs,
            "after_observation": None,
            "rollback": None,
        }

    if int(seconds) > current_seconds:
        msg = (
            f"Chỉ cho phép siết chặt timeout ({seconds}s > hiện tại {current_seconds}s). "
            "Nếu muốn nới lỏng, hãy khôi phục bằng snapshot được duyệt."
        )
        return {
            "status": "BLOCKED",
            "mode": "DRY_RUN" if what_if else "EXECUTE",
            "what_if": what_if,
            "executed": False,
            "verified": False,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "blockers": [msg],
            "before_observation": before_obs,
            "after_observation": None,
            "rollback": None,
        }

    # Gate 6: parameterized WinRM execution + independent post-write verification
    session, session_err = _open_winrm_session(target, session_factory=session_factory)
    if session is None:
        return {
            "status": "BLOCKED",
            "mode": "DRY_RUN" if what_if else "EXECUTE",
            "what_if": what_if,
            "executed": False,
            "verified": False,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "blockers": [session_err or "Không thể mở phiên WinRM."],
            "before_observation": before_obs,
            "after_observation": None,
            "rollback": None,
        }

    ps_script = _set_screenlock_powershell(
        target,
        seconds=int(seconds),
        expected_previous_seconds=current_seconds,
        what_if=what_if,
        approved=approved,
    )
    try:
        response = session.run_ps(ps_script)
    except Exception as exc:
        return {
            "status": "FAILED",
            "mode": "DRY_RUN" if what_if else "EXECUTE",
            "what_if": what_if,
            "executed": False,
            "verified": False,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "blockers": [],
            "error": f"Lỗi thực thi WinRM: {type(exc).__name__}",
            "before_observation": before_obs,
            "after_observation": None,
            "rollback": None,
        }

    if getattr(response, "status_code", 1) != 0:
        err_raw = getattr(response, "std_err", b"")
        err_text = (
            err_raw.decode("utf-8", errors="replace").strip()
            if isinstance(err_raw, bytes)
            else str(err_raw).strip()
        )
        return {
            "status": "FAILED",
            "mode": "DRY_RUN" if what_if else "EXECUTE",
            "what_if": what_if,
            "executed": False,
            "verified": False,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "blockers": [],
            "error": err_text or "Thực thi Set-ScreenLockTimeout thất bại.",
            "before_observation": before_obs,
            "after_observation": None,
            "rollback": None,
        }

    if what_if:
        return {
            "status": "DRY_RUN_READY",
            "mode": "DRY_RUN",
            "what_if": True,
            "executed": False,
            "verified": False,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "previous_seconds": current_seconds,
            "target_seconds": int(seconds),
            "blockers": [],
            "before_observation": before_obs,
            "after_observation": None,
            "rollback": None,
        }

    # Independent fresh post-write read (never trust write exit code alone!)
    after_probe = probe_winrm_screenlock(
        target,
        session_factory=session_factory,
        tcp_check=tcp_check,
    )
    after_obs = after_probe.get("observation") if after_probe.get("connected") else None
    verified = bool(
        after_obs
        and str(after_obs.get("timeout_seconds")) == str(int(seconds))
        and str(after_obs.get("screen_saver_active")) == "1"
        and str(after_obs.get("password_protected")) == "1"
    )
    if verified:
        return {
            "status": "VERIFIED",
            "mode": "EXECUTE",
            "what_if": False,
            "executed": True,
            "verified": True,
            "target_id": target.id,
            "snapshot": target.snapshot,
            "approval_ticket": ticket,
            "previous_seconds": current_seconds,
            "target_seconds": int(seconds),
            "blockers": [],
            "before_observation": before_obs,
            "after_observation": after_obs,
            "rollback": None,
        }

    rollback_result: dict[str, Any] | None = None
    final_status = "VERIFICATION_FAILED"
    if auto_rollback and target.provider == "vmware":
        rollback_result = revert_vmware_snapshot(
            config,
            target_id=target.id,
            approval_ticket=ticket,
            vmrun_path=vmrun_path,
            runner=runner,
        )
        final_status = "ROLLED_BACK" if rollback_result.get("reverted") else "ROLLBACK_FAILED"

    return {
        "status": final_status,
        "mode": "EXECUTE",
        "what_if": False,
        "executed": True,
        "verified": False,
        "target_id": target.id,
        "snapshot": target.snapshot,
        "approval_ticket": ticket,
        "previous_seconds": current_seconds,
        "target_seconds": int(seconds),
        "blockers": [],
        "error": "Đọc xác minh độc lập sau ghi không khớp giá trị timeout mục tiêu.",
        "before_observation": before_obs,
        "after_observation": after_obs,
        "rollback": rollback_result,
    }
