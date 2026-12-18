"""Unit tests for the VMware Workstation (vmrun.exe) + WinRM (pywinrm) AC11 transport.

All host vmrun.exe and WinRM interactions are simulated; zero real VMs or credentials are touched.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest

from backend import ac11_api as api
from backend import ac11_export
from compliance_ai import ac11 as engine
from compliance_ai import ac11_vmware_winrm as mod
from compliance_ai.ac11_transports import Registry


def _script_sha() -> str:
    return hashlib.sha256(mod.SCRIPT.read_bytes()).hexdigest()


@pytest.fixture
def target() -> mod.VmwareWinrmTarget:
    return mod.VmwareWinrmTarget(
        binding=api.fixture(uuid4()).binding,
        vmx_path=r"D:\VMs\ISO-Win10-Lab\ISO-Win10-Lab.vmx",
        snapshot_name="clean-before-ac11",
        computer="LAB-WIN10",
        user="ac11_lab_user",
        winrm_host="192.168.122.50",
        winrm_port=5985,
        winrm_transport="ntlm",
        winrm_user_env="LAB_WINRM_USER",
        winrm_password_env="LAB_WINRM_PASSWORD",
        approval_ticket="APR-AC11-2026-01",
        valid_until=datetime.now(UTC) + timedelta(hours=1),
        script_sha256=_script_sha(),
        disposable=True,
        recovery_authorized=True,
    )


def test_default_fail_closed_without_server_grants(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ISO_AC11_TRANSPORT", mod.DRIVER)
    monkeypatch.delenv("LAB_ENABLED", raising=False)
    monkeypatch.delenv("EXECUTION_MODE", raising=False)
    monkeypatch.delenv("ISO_AC11_VMWARE_TARGET", raising=False)
    assert not api.get_registry().available(mod.DRIVER)
    with pytest.raises(ValueError, match="fail-closed"):
        mod.configured_vmware_winrm()


def test_configured_requires_winrm_env_credentials(
    target: mod.VmwareWinrmTarget, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("LAB_ENABLED", "true")
    monkeypatch.setenv("EXECUTION_MODE", "LAB")
    monkeypatch.setenv("ISO_AC11_TRANSPORT", mod.DRIVER)
    monkeypatch.delenv("ISO_ISOLATED_TEST", raising=False)
    monkeypatch.setenv("ISO_AC11_VMWARE_TARGET", target.model_dump_json())
    monkeypatch.delenv("LAB_WINRM_USER", raising=False)
    monkeypatch.delenv("LAB_WINRM_PASSWORD", raising=False)
    with pytest.raises(ValueError, match="LAB_WINRM_USER"):
        mod.configured_vmware_winrm()
    assert not api.get_registry().available(mod.DRIVER)

    monkeypatch.setenv("LAB_WINRM_USER", "lab-user")
    monkeypatch.setenv("LAB_WINRM_PASSWORD", "super-secret-lab-only")
    loaded = mod.configured_vmware_winrm()
    assert loaded == target
    assert api.get_registry().available(mod.DRIVER)


@pytest.mark.parametrize(
    "invalid",
    [
        {"valid_until": datetime(2020, 1, 1, tzinfo=UTC)},
        {"script_sha256": "0" * 64},
        {"disposable": False},
        {"recovery_authorized": False},
        {"vmx_path": r"D:\VMs\not-a-vm.txt"},
    ],
)
def test_target_refuses_invalid_grant(
    target: mod.VmwareWinrmTarget, invalid: dict[str, object]
) -> None:
    with pytest.raises(ValueError):
        target.model_copy(update=invalid).check()


def test_target_rejects_public_ip() -> None:
    with pytest.raises(ValueError, match="RFC1918"):
        mod.VmwareWinrmTarget(
            binding=api.fixture(uuid4()).binding,
            vmx_path=r"D:\VMs\lab.vmx",
            snapshot_name="clean",
            computer="LAB-WIN10",
            user="ac11_user",
            winrm_host="8.8.8.8",
            approval_ticket="APR-001",
            valid_until=datetime.now(UTC) + timedelta(hours=1),
            script_sha256=_script_sha(),
            disposable=True,
            recovery_authorized=True,
        )


@pytest.fixture
def simulated_vmware_winrm(
    target: mod.VmwareWinrmTarget, monkeypatch: pytest.MonkeyPatch
) -> dict[str, object]:
    monkeypatch.setenv("LAB_WINRM_USER", "ac11_lab_user")
    monkeypatch.setenv("LAB_WINRM_PASSWORD", "NEVER_LEAK_THIS_SECRET_999")
    events: list[str] = []
    vmrun_calls: list[list[str]] = []
    state: dict[str, object] = {
        "seconds": 900,
        "snapshots": [target.snapshot_name, "other-snap"],
        "override": {},
        "tamper_after_write": None,
    }

    def fake_vmrun(argv: list[str], **_kwargs: object) -> SimpleNamespace:
        vmrun_calls.append(list(argv))
        cmd = argv[1]
        events.append(f"vmrun:{cmd}")
        if cmd == "listSnapshots":
            snaps = list(state["snapshots"])  # type: ignore[arg-type]
            out = f"Total snapshots: {len(snaps)}\n" + "\n".join(snaps) + "\n"
            return SimpleNamespace(returncode=0, stdout=out, stderr="")
        if cmd == "revertToSnapshot":
            state["seconds"] = 900
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        return SimpleNamespace(returncode=1, stdout="", stderr="unsupported")

    class FakeWinrmSession:
        def run_ps(self, script: str) -> SimpleNamespace:
            if "op='what_if'" in script:
                op = "what_if"
                changed = False
            elif "op='apply'" in script:
                op = "apply"
                changed = True
                tamper = state["tamper_after_write"]
                state["seconds"] = tamper if tamper is not None else 300
            else:
                op = "read"
                changed = False
            events.append(f"winrm:{op}")
            b = target.binding
            payload = {
                "op": op,
                "computer": target.computer,
                "user": target.user,
                "sid": b.user_sid,
                "profile": b.profile_id,
                "seconds": state["seconds"],
                "active": "1",
                "secure": "1",
                "changed": changed,
                "observed_at": datetime.now(UTC).isoformat(),
            }
            payload.update(state["override"])  # type: ignore[arg-type]
            return SimpleNamespace(
                status_code=0,
                std_out=json.dumps(payload).encode("utf-8"),
                std_err=b"",
            )

    monkeypatch.setattr(mod, "locate_vmrun", lambda explicit=None: Path(r"C:\VMware\vmrun.exe"))
    monkeypatch.setattr(mod.subprocess, "run", fake_vmrun)
    monkeypatch.setattr(
        mod,
        "_default_winrm_session",
        lambda endpoint, user, password, transport: FakeWinrmSession(),
    )
    return {"events": events, "vmrun_calls": vmrun_calls, "state": state}


def test_missing_snapshot_blocks_read_and_write(
    target: mod.VmwareWinrmTarget, simulated_vmware_winrm: dict[str, object]
) -> None:
    state = simulated_vmware_winrm["state"]
    assert isinstance(state, dict)
    state["snapshots"] = ["different-snapshot"]
    port = mod.VmwareWinrmPort(target)
    with pytest.raises(ValueError, match="snapshot"):
        port.read_screen_lock(target.binding)


def test_full_vmware_winrm_contract_and_secret_redaction(
    target: mod.VmwareWinrmTarget, simulated_vmware_winrm: dict[str, object]
) -> None:
    events = simulated_vmware_winrm["events"]
    state = simulated_vmware_winrm["state"]
    assert isinstance(events, list) and isinstance(state, dict)

    reg = Registry(vmware_target=target)
    assert reg.available(mod.DRIVER)

    def open_session(snapshot: dict[str, object] | None = None):
        return reg.resolve(mod.DRIVER, target.binding, None, target.script_sha256, snapshot)

    operator, approver, verifier = uuid4(), uuid4(), uuid4()
    session = open_session()
    doc = engine.propose(
        target.binding,
        uuid4(),
        operator,
        300,
        "research-screen-lock-v1",
        target.script_sha256,
        session.transport,
    )
    assert doc["transport"] == "WINRM"
    assert doc["is_synthetic"] is False
    assert doc["actual_lab_execution"] is False

    # Cannot execute before approval.
    with pytest.raises(ValueError):
        engine.execute(doc, operator, session.transport)

    engine.approve(doc, approver, "consultant", "Phê duyệt thử VMware/WinRM đúng phạm vi")
    engine.execute(doc, operator, session.transport)
    # At-most-once execution guard: second call is a no-op.
    engine.execute(doc, operator, session.transport)
    assert events.count("winrm:what_if") == 1
    assert events.count("winrm:apply") == 1
    assert events.index("winrm:what_if") < events.index("winrm:apply")
    assert doc["state"] == "WAITING_VERIFICATION"
    assert doc["actual_lab_execution"] is True

    # Independent measurement + verification.
    session = open_session(session.snapshot())
    engine.measure(doc, operator, session.transport)
    assert doc["state"] == "AWAITING_VERIFICATION"
    engine.verify(doc, verifier, "verifier", "Đọc độc lập WinRM khớp 300 giây")
    assert doc["state"] == "VERIFIED"

    # Authorized recovery via vmrun revertToSnapshot + fresh read.
    session = open_session(session.snapshot())
    engine.recover(doc, approver, session.transport)
    assert doc["state"] == "ROLLED_BACK"
    assert state["seconds"] == 900
    assert "vmrun:revertToSnapshot" in events
    assert [e["payload"]["seconds"] for e in doc["evidence"]] == [900, 300, 900]

    # Ensure secret password never leaked into doc, snapshot, or export.
    serialized = json.dumps(doc, ensure_ascii=False) + json.dumps(session.snapshot())
    assert "NEVER_LEAK_THIS_SECRET_999" not in serialized
    raw_pdf, mime = ac11_export.render(doc, "pdf")
    assert mime == "application/pdf" and len(raw_pdf) > 500
    view = ac11_export.remediation_view(doc)
    assert "LAB VMware Workstation" in view["records"][0]["document"]["actions"][0]["steps"]


def test_post_write_mismatch_triggers_auto_rollback_when_enabled(
    target: mod.VmwareWinrmTarget, simulated_vmware_winrm: dict[str, object]
) -> None:
    events = simulated_vmware_winrm["events"]
    state = simulated_vmware_winrm["state"]
    assert isinstance(events, list) and isinstance(state, dict)
    state["tamper_after_write"] = 600  # Simulates unexpected value after write.

    strict_target = target.model_copy(update={"auto_rollback_on_mismatch": True})
    port = mod.VmwareWinrmPort(strict_target)
    before = port.read_screen_lock(strict_target.binding)
    plan = engine.Plan(
        binding=strict_target.binding,
        before=before,
        target_seconds=300,
        requested_by=uuid4(),
        operator=uuid4(),
        policy_version="research-screen-lock-v1",
        script_sha256=strict_target.script_sha256,
        expires_at=datetime.now(UTC) + timedelta(minutes=30),
    )
    # set_timeout without what_if must fail closed.
    with pytest.raises(ValueError, match="WhatIf"):
        port.set_timeout(plan)

    dry = port.what_if(plan)
    assert dry.what_if is True
    ok = port.set_timeout(plan)
    assert ok is False
    assert port.last_rollback_triggered is True
    assert "vmrun:revertToSnapshot" in events
    assert state["seconds"] == 900
