"""CLI for A2: read-only `iso-a8-lab` probe, A.8.8 before->apply->after dossier + scan pack,
and end-to-end zlib1g VERIFY -> CLOSED verification rehearsal.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from io import TextIOWrapper
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend import remediation  # noqa: E402
from backend.scope56 import build_scope  # noqa: E402
from evidence_collectors.a88_verification_dossier import (  # noqa: E402
    build_os_patch_dossier,
    build_periodic_scan_dossier,
    capture_container_package_state,
    inspect_patch_dossier_with_control_packages,
    verify_and_close_zlib1g_action,
)


def run_rehearsal(output_dir: Path, *, capture_live: bool) -> dict[str, Any]:
    assessment_id = "781f9732-aab8-46ec-9399-d2f51d201d9e"
    result: dict[str, Any] = {}
    asset_id = "08b11382ce92"
    if capture_live:
        live = capture_container_package_state("iso-a8-lab", "zlib1g")
        result["live_container_read"] = live
        asset_id = live["asset_id"]

    pkg_dir = output_dir / assessment_id / "A.8.8"
    patch_dossier = build_os_patch_dossier(
        pkg_dir,
        asset_id=asset_id,
        os_family="debian-12-bookworm",
        patch_id="zlib1g:amd64=1:1.2.13.dfsg-1+deb12u1",
        before_build="1:1.2.13.dfsg-1",
        after_build="1:1.2.13.dfsg-1+deb12u1",
        approval_reference="APR-A88-ZLIB1G-1a57e315",
        before_observed_at="2026-12-01T12:48:58+00:00",
        approved_at="2026-12-01T12:49:10+00:00",
        executed_at="2026-12-01T12:49:52+00:00",
        after_observed_at="2026-12-01T12:49:53+00:00",
        extra_notes={
            "advisory": "DLA-4951-1 / CVE-2026-27171 / CVE-2026-85091",
            "cve_2023_45853_scope": "MiniZip not built in Debian zlib1g:amd64 binary package",
        },
    )
    inspected = inspect_patch_dossier_with_control_packages(assessment_id, output_dir)
    scan_dossier = build_periodic_scan_dossier(
        output_dir / "periodic-scans",
        asset_id=asset_id,
        cadence_policy="Định kỳ hằng ngày 13:00 (UTC+7) và Chủ nhật 19:15 (UTC+7)",
        advisory_source="Debian Security Tracker snapshot (5d349731...)",
        is_simulated_advisory=False,
        scans=[
            {
                "period_label": "2026-12-04 13:00",
                "asset_id": asset_id,
                "observed_at": "2026-12-04T06:00:01+00:00",
                "package_count": 105,
                "matched_advisories": 53,
                "on_schedule": True,
                "sha256": "4eab850e2a3924c98509cafc8329414c8ac88be52b72985648d6a96c6c0cef3b",
            },
            {
                "period_label": "2026-12-05 13:00",
                "asset_id": asset_id,
                "observed_at": "2026-12-05T06:00:03+00:00",
                "package_count": 105,
                "matched_advisories": 53,
                "on_schedule": True,
                "sha256": "5f52e126d8e07b17650c15bfc0beb71c794bbca7fa1d8d07f80ae2059f18c453",
            },
            {
                "period_label": "2026-12-06 19:15",
                "asset_id": asset_id,
                "observed_at": "2026-12-06T12:15:03+00:00",
                "package_count": 105,
                "matched_advisories": 53,
                "on_schedule": True,
                "sha256": "02e21b987ca4546ab320d593fbd5c35e6a52b0575b9d9fd7db5d653ad3431889",
            },
        ],
    )

    # Rehearse legitimate VERIFY -> CLOSED on a zlib1g action in AWAITING_VERIFICATION.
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
    base_scope = build_scope(
        assessment_id,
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
    a88_before = next(c for c in base_scope["controls"] if c["control_id"] == "A.8.8")
    finding_doc = remediation.finding(
        a88_before,
        "zlib1g:amd64 1:1.2.13.dfsg-1 cần nâng lên 1:1.2.13.dfsg-1+deb12u1 theo DLA-4951-1.",
        asset_id,
        "Phiên bản gói cũ trong container lab Debian 12.",
        "high",
        criterion_index=1,
    )
    action_item = remediation.action(
        {
            "title": "Nâng gói zlib1g:amd64 trên container lab Debian 12",
            "steps": "Áp dụng bản sửa bookworm-security và đo lại bằng dpkg-query.",
            "acceptance": "zlib1g:amd64 đạt 1:1.2.13.dfsg-1+deb12u1, container healthy.",
            "tasks": ["Đo trước, áp dụng gói .deb đã ký và đo lại bằng dpkg-query"],
        },
        "CONSULTANT_APPROVED_LAB_PLAN",
    )
    finding_doc["actions"].append(action_item)
    action_id = action_item["action_id"]
    after_scope = build_scope(
        assessment_id,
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
    a88_after = next(c for c in after_scope["controls"] if c["control_id"] == "A.8.8")

    # Simulate realistic lifecycle up to AWAITING_VERIFICATION before independent VERIFY -> CLOSED.
    finding_doc = remediation.transition(
        finding_doc,
        action_id,
        "approve",
        {"assignee": "operator-toan", "due_date": "2026-12-31"},
        "consultant-khoa",
        "consultant",
        a88_before,
    )
    task_id = finding_doc["actions"][0]["tasks"][0]["task_id"]
    finding_doc = remediation.transition(
        finding_doc, action_id, "task", {"task_id": task_id, "done": True},
        "operator-toan", "operator", a88_after,
    )
    finding_doc = remediation.transition(
        finding_doc, action_id, "attach", {"evidence_id": post_ev["evidence_id"]},
        "operator-toan", "operator", a88_after,
    )
    finding_doc = remediation.transition(
        finding_doc, action_id, "submit", {}, "operator-toan", "operator", a88_after
    )
    closure = verify_and_close_zlib1g_action(
        assessment_id=assessment_id,
        finding_doc=finding_doc,
        action_id=action_id,
        post_evidence=post_ev,
        verifier_id="verifier-tu",
        verifier_note=(
            "Đã xác minh độc lập biên nhận WEB-c754c18490a80adb7a2b717223c674bf: "
            "zlib1g:amd64 đạt 1:1.2.13.dfsg-1+deb12u1, CVE-2023-45853 không áp dụng gói nhị phân."
        ),
        close_after_verify=True,
    )

    result.update(
        patch_dossier=patch_dossier["preflight"],
        control_package_inspect={
            "items_count": len(inspected["items"]),
            "issues": inspected["issues"],
        },
        periodic_scan_dossier=scan_dossier,
        zlib1g_closure={
            "action_id": closure["action_id"],
            "final_state": closure["final_state"],
            "cited_evidence_ids": closure["verification"]["cited_evidence_ids"],
            "outcome": closure["verification"]["outcome"],
            "history_events": len(closure["finding_document"]["history"]),
        },
    )
    result["summary_sha256"] = hashlib.sha256(
        json.dumps(result, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return result


def main() -> int:
    if isinstance(sys.stdout, TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("work/a88-verification-rehearsal"),
        help="Thư mục xuất hồ sơ trước-áp dụng-sau và lịch sử quét.",
    )
    parser.add_argument(
        "--capture-live-container",
        action="store_true",
        help="Đọc chỉ đọc trực tiếp từ container Docker iso-a8-lab đang chạy.",
    )
    args = parser.parse_args()
    summary = run_rehearsal(args.output_dir, capture_live=args.capture_live_container)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    ok = (
        summary["patch_dossier"]["ready_for_review"]
        and summary["control_package_inspect"]["items_count"] == 3
        and summary["zlib1g_closure"]["final_state"] == "CLOSED"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
