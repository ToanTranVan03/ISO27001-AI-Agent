"""Tests for A2: A.8.8 patch dossier, periodic scan pack, and zlib1g VERIFY closure."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from backend import remediation
from backend.scope56 import build_scope
from evidence_collectors.a88_verification_dossier import (
    build_os_patch_dossier,
    build_periodic_scan_dossier,
    capture_container_package_state,
    inspect_patch_dossier_with_control_packages,
    verify_and_close_zlib1g_action,
)

ASSESSMENT_ID = "781f9732-aab8-46ec-9399-d2f51d201d9e"


def _setup_awaiting_zlib1g_finding() -> tuple[dict, str, dict, dict]:
    baseline_ev = {
        "evidence_id": "WEB-9c1580733fc5c1f422b4ba898e357ac9",
        "evidence_type": "EVID_TECH_VULN_CONFIG",
        "source": "upload-source://A.8.8/doi-chieu-a88-debian-part1.json",
        "sha256_hash": "2cf8efbd08a1f01498e7ef977c22600ab4a5e305eca2860662e44909a0e1e038",
        "is_synthetic": False,
        "source_quality": {"usable": True},
    }
    post_ev = {
        "evidence_id": "WEB-c754c18490a80adb7a2b717223c674bf",
        "evidence_type": "EVID_TECH_VULN_CONFIG",
        "source": "upload-source://A.8.8/a88-zlib1g-before-after-1201.json",
        "sha256_hash": "e6e07a23e973e0d49a45c22bd405ee366655b0f96362982cee7ead160dd56f67",
        "is_synthetic": False,
        "source_quality": {"usable": True},
    }
    before_scope = build_scope(
        ASSESSMENT_ID,
        {
            "controls": [
                {
                    "control_id": "A.8.8",
                    "conclusion": "Non-Compliant",
                    "assessment_state": "evaluated",
                    "workflow_status": "DONE",
                    "latest_evaluation_id": "a88-zlib1g-eval",
                    "evidence": [baseline_ev],
                    "evaluation_history": [],
                }
            ],
            "company_snapshot_hash": "a88-lab-snapshot",
        },
    )
    after_scope = build_scope(
        ASSESSMENT_ID,
        {
            "controls": [
                {
                    "control_id": "A.8.8",
                    "conclusion": "Non-Compliant",
                    "assessment_state": "evaluated",
                    "workflow_status": "DONE",
                    "latest_evaluation_id": "a88-zlib1g-eval",
                    "evidence": [baseline_ev, post_ev],
                    "evaluation_history": [],
                }
            ],
            "company_snapshot_hash": "a88-lab-snapshot",
        },
    )
    c_before = next(c for c in before_scope["controls"] if c["control_id"] == "A.8.8")
    c_after = next(c for c in after_scope["controls"] if c["control_id"] == "A.8.8")

    doc = remediation.finding(
        c_before,
        "zlib1g:amd64 cần nâng bản vá DLA-4951-1",
        "08b11382ce92",
        "Phiên bản 1:1.2.13.dfsg-1 cũ hơn mốc sửa",
        "high",
        criterion_index=1,
    )
    action = remediation.action(
        {
            "title": "Nâng gói zlib1g:amd64",
            "steps": "Áp dụng gói đã ký và đo lại bằng dpkg-query",
            "acceptance": "Đạt 1:1.2.13.dfsg-1+deb12u1",
            "tasks": ["Thực thi cập nhật và lưu biên nhận trước-sau"],
        },
        "CONSULTANT_APPROVED_LAB_PLAN",
    )
    doc["actions"].append(action)
    aid = action["action_id"]
    doc = remediation.transition(
        doc, aid, "approve", {"assignee": "operator-toan", "due_date": "2026-12-31"},
        "consultant-khoa", "consultant", c_before,
    )
    tid = doc["actions"][0]["tasks"][0]["task_id"]
    doc = remediation.transition(
        doc, aid, "task", {"task_id": tid, "done": True}, "operator-toan", "operator", c_after
    )
    doc = remediation.transition(
        doc, aid, "attach", {"evidence_id": post_ev["evidence_id"]},
        "operator-toan", "operator", c_after,
    )
    doc = remediation.transition(
        doc, aid, "submit", {}, "operator-toan", "operator", c_after
    )
    return doc, aid, post_ev, c_after


def test_patch_dossier_passes_os_patch_preflight_and_control_packages(tmp_path: Path) -> None:
    folder = tmp_path / ASSESSMENT_ID / "A.8.8"
    dossier = build_os_patch_dossier(
        folder,
        asset_id="08b11382ce92",
        os_family="debian-12-bookworm",
        patch_id="zlib1g:amd64=1:1.2.13.dfsg-1+deb12u1",
        before_build="1:1.2.13.dfsg-1",
        after_build="1:1.2.13.dfsg-1+deb12u1",
        approval_reference="APR-1a57e315",
        before_observed_at="2026-12-01T12:48:58+00:00",
        approved_at="2026-12-01T12:49:10+00:00",
        executed_at="2026-12-01T12:49:52+00:00",
        after_observed_at="2026-12-01T12:49:53+00:00",
    )
    assert dossier["preflight"]["ready_for_review"] is True
    assert dossier["preflight"]["issues"] == []
    assert dossier["intake_manifest"] is not None

    inspected = inspect_patch_dossier_with_control_packages(ASSESSMENT_ID, tmp_path)
    assert len(inspected["items"]) == 3
    assert inspected["issues"] == []


def test_periodic_scan_dossier_validates_chronology_and_rejects_bad_asset(
    tmp_path: Path,
) -> None:
    valid_scans = [
        {
            "period_label": "2026-12-04",
            "asset_id": "08b11382ce92",
            "observed_at": "2026-12-04T06:00:01+00:00",
            "package_count": 105,
            "matched_advisories": 53,
            "on_schedule": True,
            "sha256": "a" * 64,
        },
        {
            "period_label": "2026-12-05",
            "asset_id": "08b11382ce92",
            "observed_at": "2026-12-05T06:00:03+00:00",
            "package_count": 105,
            "matched_advisories": 53,
            "on_schedule": True,
            "sha256": "b" * 64,
        },
    ]
    report = build_periodic_scan_dossier(
        tmp_path,
        asset_id="08b11382ce92",
        cadence_policy="Daily 13:00 UTC+7",
        advisory_source="Debian Tracker",
        is_simulated_advisory=False,
        scans=valid_scans,
    )
    assert report["ready_for_review"] is True
    assert report["on_schedule_periods"] == 2
    saved = json.loads(Path(report["file"]).read_text(encoding="utf-8"))
    assert saved["is_simulated_advisory"] is False

    bad_scans = [valid_scans[0], {**valid_scans[1], "asset_id": "OTHER-ASSET"}]
    with pytest.raises(ValueError, match="asset_id"):
        build_periodic_scan_dossier(
            tmp_path,
            asset_id="08b11382ce92",
            cadence_policy="Daily",
            advisory_source="Debian Tracker",
            is_simulated_advisory=False,
            scans=bad_scans,
        )


def test_zlib1g_closure_blocks_self_verification_and_closes_when_independent() -> None:
    doc, action_id, post_ev, _ = _setup_awaiting_zlib1g_finding()

    # 1. Assignee cannot self-verify.
    with pytest.raises(PermissionError, match="tự xác minh"):
        verify_and_close_zlib1g_action(
            assessment_id=ASSESSMENT_ID,
            finding_doc=doc,
            action_id=action_id,
            post_evidence=post_ev,
            verifier_id="operator-toan",
            verifier_note="Tự xác minh không hợp lệ phải bị chặn.",
        )

    # 2. Independent verifier closes cleanly via VERIFY -> CLOSED citing post evidence.
    closed = verify_and_close_zlib1g_action(
        assessment_id=ASSESSMENT_ID,
        finding_doc=doc,
        action_id=action_id,
        post_evidence=post_ev,
        verifier_id="verifier-tu",
        verifier_note=(
            "Xác minh độc lập biên nhận sau vá zlib1g:amd64 1:1.2.13.dfsg-1+deb12u1 "
            "và loại trừ MiniZip."
        ),
        close_after_verify=True,
    )
    assert closed["final_state"] == "CLOSED"
    assert closed["verification"]["outcome"] == "accepted"
    assert closed["verification"]["cited_evidence_ids"] == [post_ev["evidence_id"]]
    # Original baseline evidence remains intact and immutable.
    assert closed["finding_document"]["baseline"]["evidence"][0]["evidence_id"] == (
        "WEB-9c1580733fc5c1f422b4ba898e357ac9"
    )

    # 3. Attempting to close again on a mutated review_token fails closed.
    verified_only = verify_and_close_zlib1g_action(
        assessment_id=ASSESSMENT_ID,
        finding_doc=doc,
        action_id=action_id,
        post_evidence=post_ev,
        verifier_id="verifier-tu",
        verifier_note="Xác minh độc lập trước khi kiểm tra token đổi.",
        close_after_verify=False,
    )
    stale_control = {**verified_only["control"], "review_token": "0" * 64}
    with pytest.raises(ValueError, match="Thẩm định đã cũ"):
        remediation.transition(
            verified_only["finding_document"],
            action_id,
            "close",
            {"note": "Đóng trên token cũ"},
            "verifier-tu",
            "verifier",
            stale_control,
        )


def test_capture_container_package_state_parses_readonly_docker_output(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    outputs = iter(
        [
            "08b11382ce92abcdef1234567890|sha256:img123|running|none\n",
            "zlib1g\tamd64\t1:1.2.13.dfsg-1\tzlib\t1:1.2.13.dfsg-1\tinstall ok installed\n",
            "base-files\t12.4+deb12u15\nzlib1g\t1:1.2.13.dfsg-1\n",
        ]
    )

    def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(cmd, 0, stdout=next(outputs), stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    obs = capture_container_package_state("iso-a8-lab", "zlib1g")
    assert obs["read_only"] is True
    assert obs["asset_id"] == "08b11382ce92"
    assert obs["network_mode"] == "none"
    assert obs["package"]["binary_version"] == "1:1.2.13.dfsg-1"
    assert obs["total_installed_packages"] == 2
