"""Wave 3 tests: AC11 write + VMware rollback, Postgres runner, and Qwen56 checkpoint."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from compliance_ai import actions, lab
from scripts import run_56_qwen_checkpoint as ckpt
from scripts import run_postgres_tests as pg_runner


def _lab_config(
    tmp_path: Path,
    *,
    enabled: bool = True,
    approval_ticket: str | None = "CHG-AC11-001",
) -> lab.LabConfig:
    vmx = tmp_path / "win11-lab.vmx"
    vmx.write_text(".encoding = 'UTF-8'\n", encoding="utf-8")
    return lab.LabConfig(
        enabled=enabled,
        network="isolated",
        targets=[
            lab.Target(
                id="win11-lab-01",
                hostname="WIN11-LAB-01",
                snapshot="clean-baseline-2026",
                provider="vmware",
                vmx_path=str(vmx),
                winrm_host="192.168.56.101",
                winrm_port=5985,
                allowed_user="lab-test-user",
                approval_ticket=approval_ticket,
            )
        ],
    )


def _fake_vmware_probe(*, snapshot_verified: bool = True, vm_running: bool = True):
    return {
        "provider": "vmware",
        "available": True,
        "vmrun_path": "C:/Program Files (x86)/VMware/VMware Workstation/vmrun.exe",
        "vm_running": vm_running,
        "snapshot_verified": snapshot_verified,
        "running_vms": ["win11-lab.vmx"] if vm_running else [],
        "error": None if (vm_running and snapshot_verified) else "Snapshot chưa xác minh.",
    }


def _make_winrm_session_factory(
    *,
    initial_timeout: str = "600",
    after_timeout: str = "300",
    write_rc: int = 0,
):
    state: dict[str, Any] = {"reads": 0, "ps_calls": []}

    class FakeSession:
        def run_ps(self, script: str):
            state["ps_calls"].append(script)
            if "ConvertTo-Json" in script and "timeout_seconds" in script:
                state["reads"] += 1
                timeout_val = initial_timeout if state["reads"] == 1 else after_timeout
                payload = {
                    "computer": "WIN11-LAB-01",
                    "user": "lab-test-user",
                    "screen_saver_active": "1",
                    "password_protected": "1",
                    "timeout_seconds": timeout_val,
                }
                return SimpleNamespace(
                    status_code=0,
                    std_out=json.dumps(payload).encode("utf-8"),
                    std_err=b"",
                )
            return SimpleNamespace(
                status_code=write_rc,
                std_out=b'{"written": true}',
                std_err=b"" if write_rc == 0 else b"Write failed",
            )

    def factory(target, username, password):
        return FakeSession()

    return factory, state


def test_ac11_fail_closed_blocks_disabled_missing_ticket_and_snapshot(tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_WINRM_USER", "lab-test-user")
    monkeypatch.setenv("LAB_WINRM_PASSWORD", "LocalOnlyTestPass!2026")

    # 1. Disabled config (default safe state) must block immediately
    disabled_cfg = _lab_config(tmp_path, enabled=False)
    res_disabled = lab.apply_screenlock_timeout(
        disabled_cfg,
        target_id="win11-lab-01",
        seconds=300,
        approval_ticket="CHG-AC11-001",
        what_if=False,
        approved=True,
    )
    assert res_disabled["status"] == "BLOCKED"
    assert res_disabled["executed"] is False
    assert any("enabled=false" in b for b in res_disabled["blockers"])

    # 2. Missing approval_ticket / unapproved write / unknown target blocked
    enabled_cfg = _lab_config(tmp_path, enabled=True)
    res_no_ticket = lab.apply_screenlock_timeout(
        enabled_cfg,
        target_id="win11-lab-01",
        seconds=300,
        approval_ticket="",
        what_if=False,
        approved=True,
    )
    assert res_no_ticket["status"] == "BLOCKED"
    assert any("approval_ticket" in b for b in res_no_ticket["blockers"])

    res_unapproved = lab.apply_screenlock_timeout(
        enabled_cfg,
        target_id="win11-lab-01",
        seconds=300,
        approval_ticket="CHG-AC11-001",
        what_if=False,
        approved=False,
    )
    assert res_unapproved["status"] == "BLOCKED"
    assert any("approved=True" in b for b in res_unapproved["blockers"])

    # 3. Missing snapshot blocked during preflight
    factory, _ = _make_winrm_session_factory()
    monkeypatch.setattr(
        lab,
        "probe_vmware",
        lambda *a, **kw: _fake_vmware_probe(snapshot_verified=False),
    )
    res_no_snap = lab.apply_screenlock_timeout(
        enabled_cfg,
        target_id="win11-lab-01",
        seconds=300,
        approval_ticket="CHG-AC11-001",
        what_if=False,
        approved=True,
        session_factory=factory,
        tcp_check=lambda *_: True,
    )
    assert res_no_snap["status"] == "BLOCKED"
    assert any("snapshot" in b.lower() for b in res_no_snap["blockers"])

    # 4. Loosening timeout (900 > current 600) blocked
    monkeypatch.setattr(
        lab,
        "probe_vmware",
        lambda *a, **kw: _fake_vmware_probe(snapshot_verified=True),
    )
    res_loosen = lab.apply_screenlock_timeout(
        enabled_cfg,
        target_id="win11-lab-01",
        seconds=900,
        approval_ticket="CHG-AC11-001",
        what_if=False,
        approved=True,
        session_factory=factory,
        tcp_check=lambda *_: True,
    )
    assert res_loosen["status"] == "BLOCKED"
    assert any("siết chặt" in b for b in res_loosen["blockers"])

    # 5. Simulation boundary guard in actions.py remains intact
    actions.ensure_simulation_mode("SIMULATION")
    with pytest.raises(ValueError, match="SIMULATION"):
        actions.ensure_simulation_mode("LAB")


def test_ac11_dry_run_verified_write_and_auto_rollback_on_mismatch(tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_WINRM_USER", "lab-test-user")
    monkeypatch.setenv("LAB_WINRM_PASSWORD", "LocalOnlyTestPass!2026")
    monkeypatch.setattr(
        lab,
        "probe_vmware",
        lambda *a, **kw: _fake_vmware_probe(snapshot_verified=True),
    )
    cfg = _lab_config(tmp_path, enabled=True)

    # 1. Dry-run (-WhatIf) never mutates and returns DRY_RUN_READY
    dry_factory, dry_state = _make_winrm_session_factory(initial_timeout="600")
    res_dry = lab.apply_screenlock_timeout(
        cfg,
        target_id="win11-lab-01",
        seconds=300,
        approval_ticket="CHG-AC11-001",
        what_if=True,
        session_factory=dry_factory,
        tcp_check=lambda *_: True,
    )
    assert res_dry["status"] == "DRY_RUN_READY"
    assert res_dry["executed"] is False
    assert res_dry["what_if"] is True
    assert "$WhatIfMode = $true" in dry_state["ps_calls"][-1]

    # 2. Approved real write + fresh independent post-write verification succeeds
    ok_factory, ok_state = _make_winrm_session_factory(initial_timeout="600", after_timeout="300")
    res_ok = lab.apply_screenlock_timeout(
        cfg,
        target_id="win11-lab-01",
        seconds=300,
        approval_ticket="CHG-AC11-001",
        what_if=False,
        approved=True,
        session_factory=ok_factory,
        tcp_check=lambda *_: True,
    )
    assert res_ok["status"] == "VERIFIED"
    assert res_ok["executed"] is True
    assert res_ok["verified"] is True
    assert res_ok["before_observation"]["timeout_seconds"] == "600"
    assert res_ok["after_observation"]["timeout_seconds"] == "300"
    assert ok_state["reads"] == 2

    # 3. Post-write verification mismatch triggers automatic vmrun revertToSnapshot rollback
    mismatch_factory, _ = _make_winrm_session_factory(initial_timeout="600", after_timeout="600")
    vmrun_calls: list[list[str]] = []

    def fake_runner(cmd, **kwargs):
        vmrun_calls.append(list(cmd))
        return subprocess.CompletedProcess(cmd, 0, stdout="Reverted", stderr="")

    res_rb = lab.apply_screenlock_timeout(
        cfg,
        target_id="win11-lab-01",
        seconds=300,
        approval_ticket="CHG-AC11-001",
        what_if=False,
        approved=True,
        auto_rollback=True,
        session_factory=mismatch_factory,
        tcp_check=lambda *_: True,
        runner=fake_runner,
    )
    assert res_rb["status"] == "ROLLED_BACK"
    assert res_rb["verified"] is False
    assert res_rb["rollback"]["reverted"] is True
    assert vmrun_calls[0][1] == "revertToSnapshot"
    assert vmrun_calls[0][3] == "clean-baseline-2026"


def test_postgres_runner_builds_isolated_test_env():
    env = pg_runner.build_test_env(
        55999,
        migrator_pw="m" * 32,
        app_pw="a" * 32,
        eval_pw="e" * 32,
    )
    assert ":55999/compliance_ai_test" in env["TEST_MIGRATION_DATABASE_URL"]
    assert ":55999/compliance_ai_test" in env["TEST_DATABASE_URL"]
    assert ":55999/compliance_ai_test" in env["TEST_EVALUATOR_DATABASE_URL"]
    assert env["EXECUTION_MODE"] == "SIMULATION"
    assert env["LAB_ENABLED"] == "false"


def test_qwen56_checkpoint_runner_atomic_save_and_resume(tmp_path):
    all_56 = ckpt.sorted_56_controls()
    assert len(all_56) == 56
    assert sum(1 for c in all_56 if c.startswith("A.6.")) == 8
    assert sum(1 for c in all_56 if c.startswith("A.7.")) == 14
    assert sum(1 for c in all_56 if c.startswith("A.8.")) == 34

    ckpt_path = tmp_path / "qwen56.json"
    calls: list[str] = []

    def fake_eval_first(cid: str) -> dict:
        calls.append(cid)
        if cid == "A.7.1":
            return {
                "control_id": cid,
                "group": "A.7",
                "status": "DEGRADED",
                "selection_mode": "REACT_DEGRADED_MODEL_ERROR",
                "matched_expected": False,
                "elapsed_seconds": 1.2,
            }
        return {
            "control_id": cid,
            "group": cid.rsplit(".", 1)[0],
            "status": "COMPLETED",
            "selection_mode": ckpt.REAL_SELECTION_MODE,
            "matched_expected": True,
            "elapsed_seconds": 2.5,
        }

    first = ckpt.run_checkpoint_batch(
        checkpoint_file=ckpt_path,
        controls=["A.6.1", "A.7.1", "A.8.4"],
        resume=False,
        num_ctx=8192,
        timeout=90.0,
        evaluator=fake_eval_first,
    )
    assert ckpt_path.is_file()
    assert not ckpt_path.with_suffix(".json.tmp").exists()
    assert calls == ["A.6.1", "A.7.1", "A.8.4"]
    assert first["summary"]["completed_count"] == 2
    assert first["summary"]["degraded_count"] == 1
    assert first["ollama_num_ctx"] == 8192

    # Second run with resume=True skips A.6.1 & A.8.4, retries degraded A.7.1 and runs A.8.8
    calls.clear()

    def fake_eval_second(cid: str) -> dict:
        calls.append(cid)
        return {
            "control_id": cid,
            "group": cid.rsplit(".", 1)[0],
            "status": "COMPLETED",
            "selection_mode": ckpt.REAL_SELECTION_MODE,
            "matched_expected": True,
            "elapsed_seconds": 2.1,
        }

    second = ckpt.run_checkpoint_batch(
        checkpoint_file=ckpt_path,
        controls=["A.6.1", "A.7.1", "A.8.4", "A.8.8"],
        resume=True,
        num_ctx=8192,
        timeout=90.0,
        evaluator=fake_eval_second,
    )
    assert calls == ["A.7.1", "A.8.8"]
    assert second["summary"]["skipped_from_checkpoint"] == ["A.6.1", "A.8.4"]
    assert second["summary"]["completed_count"] == 4
    assert second["summary"]["degraded_count"] == 0
    assert second["results"]["A.8.8"]["selection_mode"] == "REAL_OLLAMA_QWEN25_7B"
