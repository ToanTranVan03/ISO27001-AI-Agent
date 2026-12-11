"""Tests for A3 (AC11): VMware Workstation + WinRM read-only preflight and fail-closed safety."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from compliance_ai.lab import (
    LabConfig,
    Target,
    preview,
    probe_hyperv,
    probe_vmware,
    probe_winrm_screenlock,
)

ROOT = Path(__file__).resolve().parents[1]


def test_legacy_lab_example_remains_backwards_compatible_and_blocked() -> None:
    report = preview(ROOT / "configs" / "lab.example.yaml", dry_run=False)
    assert report["mode"] == "CONFIG_CHECK"
    assert report["status"] == "BLOCKED"
    assert report["connected"] is False
    assert report["executed"] is False
    assert report["targets"] == ["windows-training-client"]


def test_target_rejects_public_ip_and_hardcoded_secret_fields() -> None:
    with pytest.raises(ValidationError, match="winrm_host"):
        Target(
            id="bad-public-target",
            hostname="LAB-WIN11-01",
            snapshot="clean-snap",
            winrm_host="8.8.8.8",
        )

    with pytest.raises(ValidationError):
        LabConfig.model_validate(
            {
                "enabled": False,
                "network": "isolated",
                "targets": [
                    {
                        "id": "bad-secret",
                        "hostname": "LAB-WIN11-01",
                        "snapshot": "clean-snap",
                        "password": "hardcoded-forbidden",
                    }
                ],
            }
        )


def test_probe_vmware_verifies_running_vm_and_snapshot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    vmx = tmp_path / "LAB-WIN11-01.vmx"
    vmx.write_text(".encoding = 'UTF-8'\n", encoding="utf-8")
    fake_vmrun = tmp_path / "vmrun.exe"
    fake_vmrun.write_text("", encoding="utf-8")

    def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        if cmd[1] == "list":
            return subprocess.CompletedProcess(
                cmd, 0, stdout=f"Total running VMs: 1\n{vmx}\n", stderr=""
            )
        if cmd[1] == "listSnapshots":
            return subprocess.CompletedProcess(
                cmd, 0, stdout="Total snapshots: 1\nclean-before-ac11\n", stderr=""
            )
        raise AssertionError(f"Unexpected vmrun command: {cmd}")

    monkeypatch.setattr(subprocess, "run", fake_run)
    target = Target(
        id="win-vm-01",
        hostname="LAB-WIN11-01",
        snapshot="clean-before-ac11",
        provider="vmware",
        vmx_path=str(vmx),
    )
    ok = probe_vmware(target, vmrun_path=fake_vmrun)
    assert ok["available"] is True
    assert ok["vm_running"] is True
    assert ok["snapshot_verified"] is True
    assert ok["error"] is None

    missing_snap_target = target.model_copy(update={"snapshot": "nonexistent-snapshot"})
    bad = probe_vmware(missing_snap_target, vmrun_path=fake_vmrun)
    assert bad["vm_running"] is True
    assert bad["snapshot_verified"] is False
    assert "snapshot" in str(bad["error"]).lower()


def test_probe_hyperv_handles_permission_denied_gracefully(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(
            cmd,
            1,
            stdout="",
            stderr="You do not have the required permission to complete this task.",
        )

    monkeypatch.setattr(subprocess, "run", fake_run)
    target = Target(
        id="hv-01",
        hostname="LAB-WIN11-01",
        snapshot="clean-snap",
        provider="hyperv",
    )
    res = probe_hyperv(target)
    assert res["available"] is False
    assert res["vm_running"] is False
    assert "permission" in str(res["error"]).lower()


def test_winrm_probe_requires_env_creds_and_checks_allowlist(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = Target(
        id="win-vm-01",
        hostname="LAB-WIN11-01",
        snapshot="clean-before-ac11",
        provider="vmware",
        winrm_host="192.168.159.130",
        allowed_user="lab-test-user",
        winrm_user_env="TEST_AC11_USER",
        winrm_password_env="TEST_AC11_PASS",
    )
    monkeypatch.delenv("TEST_AC11_USER", raising=False)
    monkeypatch.delenv("TEST_AC11_PASS", raising=False)
    missing = probe_winrm_screenlock(target, tcp_check=lambda _h, _p: True)
    assert missing["connected"] is False
    assert "TEST_AC11_USER" in str(missing["error"])

    monkeypatch.setenv("TEST_AC11_USER", "lab-test-user")
    monkeypatch.setenv("TEST_AC11_PASS", "local-synthetic-pass")

    class _FakeSession:
        def __init__(self, payload: dict[str, object]) -> None:
            self._payload = payload

        def run_ps(self, _script: str) -> SimpleNamespace:
            return SimpleNamespace(
                status_code=0,
                std_out=json.dumps(self._payload).encode("utf-8"),
                std_err=b"",
            )

    good = probe_winrm_screenlock(
        target,
        tcp_check=lambda _h, _p: True,
        session_factory=lambda _t, _u, _p: _FakeSession(
            {
                "source": "windows_hkcu_screen_saver",
                "computer": "LAB-WIN11-01",
                "user": "lab-test-user",
                "observed_at": "2026-12-11T09:00:00Z",
                "timeout_seconds": "900",
                "screen_saver_active": "1",
                "password_protected": "1",
            }
        ),
    )
    assert good["connected"] is True
    assert good["observation"]["timeout_seconds"] == "900"

    wrong_host = probe_winrm_screenlock(
        target,
        tcp_check=lambda _h, _p: True,
        session_factory=lambda _t, _u, _p: _FakeSession(
            {
                "computer": "WRONG-PC",
                "user": "lab-test-user",
                "timeout_seconds": "300",
            }
        ),
    )
    assert wrong_host["connected"] is False
    assert "allowlist" in str(wrong_host["error"]).lower()


def test_preview_respects_enabled_false_and_passes_when_vmware_winrm_ready(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    vmx = tmp_path / "LAB-WIN11-01.vmx"
    vmx.write_text(".encoding = 'UTF-8'\n", encoding="utf-8")
    fake_vmrun = tmp_path / "vmrun.exe"
    fake_vmrun.write_text("", encoding="utf-8")

    def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        if cmd[1] == "list":
            return subprocess.CompletedProcess(
                cmd, 0, stdout=f"Total running VMs: 1\n{vmx}\n", stderr=""
            )
        return subprocess.CompletedProcess(
            cmd, 0, stdout="Total snapshots: 1\nclean-before-ac11\n", stderr=""
        )

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setenv("TEST_AC11_USER", "lab-test-user")
    monkeypatch.setenv("TEST_AC11_PASS", "local-synthetic-pass")

    class _ReadySession:
        def run_ps(self, _script: str) -> SimpleNamespace:
            return SimpleNamespace(
                status_code=0,
                std_out=json.dumps(
                    {
                        "source": "windows_hkcu_screen_saver",
                        "computer": "LAB-WIN11-01",
                        "user": "lab-test-user",
                        "observed_at": "2026-12-11T09:00:00Z",
                        "timeout_seconds": "300",
                        "screen_saver_active": "1",
                        "password_protected": "1",
                    }
                ).encode("utf-8"),
                std_err=b"",
            )

    cfg_path = tmp_path / "lab.json"
    cfg_body = {
        "enabled": False,
        "network": "isolated",
        "targets": [
            {
                "id": "windows-vmware-client-01",
                "hostname": "LAB-WIN11-01",
                "snapshot": "clean-before-ac11",
                "provider": "vmware",
                "vmx_path": str(vmx),
                "winrm_host": "192.168.159.130",
                "winrm_port": 5985,
                "winrm_user_env": "TEST_AC11_USER",
                "winrm_password_env": "TEST_AC11_PASS",
                "allowed_user": "lab-test-user",
                "approval_ticket": "APR-AC11-001",
            }
        ],
    }
    cfg_path.write_text(json.dumps(cfg_body), encoding="utf-8")

    # Even when VM + WinRM are ready, enabled=false MUST remain BLOCKED (fail-closed).
    disabled = preview(
        cfg_path,
        dry_run=False,
        probe=True,
        vmrun_path=fake_vmrun,
        tcp_check=lambda _h, _p: True,
        session_factory=lambda _t, _u, _p: _ReadySession(),
    )
    assert disabled["status"] == "BLOCKED"
    assert disabled["connected"] is False

    # With enabled=true, read-only and dry-run preflights succeed cleanly.
    cfg_body["enabled"] = True
    cfg_path.write_text(json.dumps(cfg_body), encoding="utf-8")
    ready_ro = preview(
        cfg_path,
        dry_run=False,
        probe=True,
        vmrun_path=fake_vmrun,
        tcp_check=lambda _h, _p: True,
        session_factory=lambda _t, _u, _p: _ReadySession(),
    )
    assert ready_ro["status"] == "READY_READ_ONLY"
    assert ready_ro["connected"] is True
    assert ready_ro["executed"] is False

    ready_dry = preview(
        cfg_path,
        dry_run=True,
        probe=True,
        vmrun_path=fake_vmrun,
        tcp_check=lambda _h, _p: True,
        session_factory=lambda _t, _u, _p: _ReadySession(),
    )
    assert ready_dry["status"] == "READY_DRY_RUN"
    assert ready_dry["executed"] is False
