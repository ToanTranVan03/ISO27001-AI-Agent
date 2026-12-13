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
from uuid import UUID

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
    vm_id: UUID | None = None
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
                f"$vm = Get-VM -Name '{target.hostname}' -ErrorAction Stop; "
                "$snaps = @($vm | Get-VMSnapshot -ErrorAction Stop | "
                "Select-Object Name,Id,VMId); "
                "[pscustomobject]@{Name=$vm.Name;Id=[string]$vm.Id;"
                "State=[string]$vm.State;Snapshots=$snaps} | ConvertTo-Json -Depth 4 -Compress",
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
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
    if not isinstance(info, dict):
        info = {}
    state = str(info.get("State", ""))
    identity = str(info.get("Id", ""))
    try:
        actual_id = UUID(identity)
    except ValueError:
        actual_id = None
    identity_matches = (
        actual_id is not None
        and str(info.get("Name", "")).casefold() == target.hostname.casefold()
        and (target.vm_id is None or actual_id == target.vm_id)
    )
    snapshots = info.get("Snapshots", [])
    if isinstance(snapshots, dict):
        snapshots = [snapshots]
    if not isinstance(snapshots, list):
        snapshots = []
    snapshot_verified = identity_matches and any(
        isinstance(row, dict) and row.get("Name") == target.snapshot
        and str(row.get("VMId", "")).casefold() == identity.casefold()
        and bool(row.get("Id")) for row in snapshots
    )
    vm_running = identity_matches and state.casefold() in {"running", "2"}
    return {
        "provider": "hyperv",
        "available": True,
        "vm_running": vm_running,
        "vm_id": identity,
        "snapshot_verified": snapshot_verified,
        "snapshots": snapshots,
        "error": (
            "Định danh VM Hyper-V không khớp allowlist."
            if not identity_matches else "VM Hyper-V chưa chạy."
            if not vm_running else "Chưa thấy checkpoint đúng VM và tên đã đăng ký."
            if not snapshot_verified else None
        ),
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
