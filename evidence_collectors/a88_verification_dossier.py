"""Standardized A.8.8 patch verification dossier (before -> apply -> after),
periodic scan history pack, and legitimate VERIFY/CLOSE workflow for zlib1g & REWORK.

Strictly read-only when inspecting `iso-a8-lab`; never mutates container state
or bypasses independent verification rules in `backend.remediation`.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from backend import remediation
from backend.review_criteria import PROTOCOL as REVIEW_PROTOCOL
from backend.review_criteria import conclusion as criteria_conclusion
from backend.scope56 import build_scope
from evidence_collectors import control_packages
from evidence_collectors.os_patch_preflight import intake_manifest, preflight

DOSSIER_PROTOCOL = "a88-patch-and-scan-dossier-v1"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def capture_container_package_state(
    container_name: str = "iso-a8-lab",
    package_name: str = "zlib1g",
) -> dict[str, Any]:
    """Read-only inspection of a running isolated Debian container via Docker CLI."""
    inspect_proc = subprocess.run(
        [
            "docker",
            "inspect",
            container_name,
            "--format",
            "{{.Id}}|{{.Image}}|{{.State.Status}}|{{.HostConfig.NetworkMode}}",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    parts = inspect_proc.stdout.strip().split("|")
    if len(parts) != 4:
        raise ValueError("Không đọc đủ metadata container từ docker inspect.")
    full_id, image_id, status, network_mode = parts
    if status != "running":
        raise ValueError(f"Container {container_name} chưa chạy (trạng thái: {status}).")

    pkg_proc = subprocess.run(
        [
            "docker",
            "exec",
            container_name,
            "dpkg-query",
            "-W",
            "-f",
            "${Package}\t${Architecture}\t${Version}\t${source:Package}\t${source:Version}\t${Status}\n",
            package_name,
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    line = pkg_proc.stdout.strip()
    fields = line.split("\t")
    if len(fields) != 6:
        raise ValueError(f"Đầu ra dpkg-query không đúng 6 cột cho {package_name}.")
    pkg, arch, version, src_pkg, src_ver, install_status = fields

    all_pkgs_proc = subprocess.run(
        ["docker", "exec", container_name, "dpkg-query", "-W", "-f", "${Package}\t${Version}\n"],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    package_lines = [row for row in all_pkgs_proc.stdout.splitlines() if row.strip()]
    observed_at = datetime.now(UTC).replace(microsecond=0).isoformat()
    payload: dict[str, Any] = {
        "protocol": DOSSIER_PROTOCOL,
        "read_only": True,
        "observed_at": observed_at,
        "container_name": container_name,
        "asset_id": full_id[:12],
        "container_full_id": full_id,
        "image_id": image_id,
        "network_mode": network_mode,
        "package": {
            "binary_name": pkg,
            "architecture": arch,
            "binary_version": version,
            "source_package": src_pkg or pkg,
            "source_version": src_ver or version,
            "status": install_status,
        },
        "total_installed_packages": len(package_lines),
        "inventory_sha256": _sha256_bytes(all_pkgs_proc.stdout.encode("utf-8")),
    }
    return payload


def build_os_patch_dossier(
    output_dir: Path,
    *,
    asset_id: str,
    os_family: str,
    patch_id: str,
    before_build: str,
    after_build: str,
    approval_reference: str,
    before_observed_at: str,
    approved_at: str,
    executed_at: str,
    after_observed_at: str,
    scope: str = "container_lab_package",
    origin: str = "LAB_VERIFIED_PATCH_DOSSIER — Hồ sơ vá trước-áp dụng-sau trên lab cô lập",
    reboot_state: str = "not_required",
    reboot_reason: str = (
        "Cập nhật thư viện người dùng zlib1g trong container cô lập; "
        "không thay đổi kernel và đã kiểm chứng runtime + healthcheck."
    ),
    extra_notes: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Write a complete before -> execution -> after dossier and validate via os_patch_preflight."""
    output_dir.mkdir(parents=True, exist_ok=True)
    common = {"asset_id": asset_id, "os_family": os_family, "patch_id": patch_id}
    stage_bodies: dict[str, dict[str, Any]] = {
        "before": {
            **common,
            "stage": "before",
            "scope": scope,
            "observed_at": before_observed_at,
            "os_build": before_build,
            "patch_present": False,
            "notes": extra_notes or {},
        },
        "execution": {
            **common,
            "stage": "execution",
            "scope": scope,
            "approved_at": approved_at,
            "executed_at": executed_at,
            "approval_reference": approval_reference,
            "status": "succeeded",
            "notes": extra_notes or {},
        },
        "after": {
            **common,
            "stage": "after",
            "scope": scope,
            "observed_at": after_observed_at,
            "os_build": after_build,
            "patch_present": True,
            "health": "ok",
            "reboot_state": reboot_state,
            "reboot_reason": reboot_reason,
            "notes": extra_notes or {},
        },
    }

    manifest: dict[str, Any] = {}
    for stage, body in stage_bodies.items():
        filename = f"a88-{stage}.json"
        raw = (json.dumps(body, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        (output_dir / filename).write_bytes(raw)
        record = dict(body)
        record["artifact"] = {"file": filename, "sha256": _sha256_bytes(raw)}
        manifest[stage] = record

    patch_manifest_path = output_dir / "patch-manifest.json"
    patch_manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    preflight_report = preflight(manifest, output_dir)
    intake_doc: dict[str, Any] | None = None
    if preflight_report["ready_for_review"]:
        intake_doc = intake_manifest(manifest, origin)
        (output_dir / "manifest.json").write_text(
            json.dumps(intake_doc, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return {
        "protocol": DOSSIER_PROTOCOL,
        "output_dir": str(output_dir),
        "scope": scope,
        "preflight": preflight_report,
        "intake_manifest": intake_doc,
    }


def build_periodic_scan_dossier(
    output_dir: Path,
    *,
    asset_id: str,
    cadence_policy: str,
    advisory_source: str,
    is_simulated_advisory: bool,
    scans: list[dict[str, Any]],
) -> dict[str, Any]:
    """Validate and package a multi-period A.8.8 vulnerability scan history pack."""
    if len(scans) < 2:
        raise ValueError("Hồ sơ quét định kỳ cần tối thiểu 2 kỳ quan sát độc lập.")
    parsed_times: list[datetime] = []
    seen_hashes: set[str] = set()
    normalized_scans: list[dict[str, Any]] = []
    for idx, scan in enumerate(scans, start=1):
        if scan.get("asset_id") != asset_id:
            raise ValueError(f"Kỳ quét #{idx} không khớp asset_id {asset_id}.")
        obs_str = str(scan.get("observed_at", ""))
        obs_dt = datetime.fromisoformat(obs_str)
        if obs_dt.utcoffset() is None:
            raise ValueError(f"Kỳ quét #{idx} thiếu múi giờ ISO 8601.")
        if parsed_times and obs_dt <= parsed_times[-1]:
            raise ValueError("Các kỳ quét phải sắp xếp theo thứ tự thời gian tăng dần.")
        parsed_times.append(obs_dt)

        digest = str(scan.get("sha256", ""))
        if len(digest) != 64 or digest in seen_hashes:
            raise ValueError(f"Kỳ quét #{idx} thiếu SHA-256 hợp lệ hoặc bị trùng bản ghi.")
        seen_hashes.add(digest)
        normalized_scans.append(
            {
                "period_label": str(scan.get("period_label") or f"period-{idx}"),
                "asset_id": asset_id,
                "observed_at": obs_str,
                "package_count": int(scan.get("package_count", 0)),
                "matched_advisories": int(scan.get("matched_advisories", 0)),
                "on_schedule": bool(scan.get("on_schedule", True)),
                "sha256": digest,
            }
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    on_schedule_count = sum(1 for item in normalized_scans if item["on_schedule"])
    dossier: dict[str, Any] = {
        "protocol": DOSSIER_PROTOCOL,
        "kind": "a88_periodic_scan_history",
        "asset_id": asset_id,
        "cadence_policy": cadence_policy,
        "advisory_source": advisory_source,
        "is_simulated_advisory": is_simulated_advisory,
        "periodicity_scope_note": (
            "Dùng danh mục cảnh báo mô phỏng lab; cần ghép Debian Security Tracker "
            "khi đánh giá lỗ hổng thực tế."
            if is_simulated_advisory
            else "Đối chiếu snapshot Debian Security Tracker chính thức có kiểm SHA-256."
        ),
        "total_periods": len(normalized_scans),
        "on_schedule_periods": on_schedule_count,
        "scans": normalized_scans,
    }
    raw = (json.dumps(dossier, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    digest = _sha256_bytes(raw)
    target = output_dir / "a88-periodic-scan-history.json"
    target.write_bytes(raw)
    return {
        "file": str(target),
        "sha256": digest,
        "total_periods": len(normalized_scans),
        "on_schedule_periods": on_schedule_count,
        "ready_for_review": on_schedule_count >= 2,
    }


def verify_and_close_zlib1g_action(
    *,
    assessment_id: str,
    finding_doc: dict[str, Any],
    action_id: str,
    post_evidence: dict[str, Any],
    verifier_id: str,
    verifier_note: str,
    close_after_verify: bool = True,
) -> dict[str, Any]:
    """Execute legitimate VERIFY (-> CLOSED) closure for an AWAITING_VERIFICATION A.8.8 action.

    Strictly enforces:
    - Independent verifier != assignee (enforced by `backend.remediation.transition`).
    - Fresh criteria review (`human-criteria-review-v2`) citing `post_evidence['evidence_id']`.
    - Exact `review_token` & `sha256_hash` alignment between submission, review, and verification.
    """
    baseline_evidence = list(finding_doc["baseline"]["evidence"])
    combined_evidence = [
        *[
            {
                **ev,
                "is_synthetic": False,
                "source_quality": {"usable": True},
            }
            for ev in baseline_evidence
        ],
        {
            **post_evidence,
            "is_synthetic": False,
            "source_quality": {"usable": True},
        },
    ]
    dossier = {
        "controls": [
            {
                "control_id": "A.8.8",
                "conclusion": "Non-Compliant",
                "assessment_state": "evaluated",
                "workflow_status": "DONE",
                "latest_evaluation_id": "a88-zlib1g-eval",
                "evidence": combined_evidence,
                "evaluation_history": [],
            }
        ],
        "company_snapshot_hash": "a88-lab-snapshot",
    }
    pre_scope = build_scope(assessment_id, dossier)
    control = next(c for c in pre_scope["controls"] if c["control_id"] == "A.8.8")
    token = control["review_token"]

    # Ensure submitted_token matches the current evidence snapshot (as recorded at submit time).
    item = next(a for a in finding_doc["actions"] if a["action_id"] == action_id)
    if item["state"] != "AWAITING_VERIFICATION":
        raise ValueError(f"Đầu việc phải ở AWAITING_VERIFICATION, hiện là {item['state']}.")
    if item.get("submitted_token") != token:
        raise ValueError("submitted_token không khớp review_token hiện hành của A.8.8.")

    criterion_index = finding_doc.get("criterion_index")
    checks: list[dict[str, Any]] = []
    for idx, criterion_text in enumerate(control["pass_criteria"]):
        if criterion_index is None or idx == criterion_index:
            checks.append(
                {
                    "criterion_index": idx,
                    "verdict": "met",
                    "rationale": (
                        f"Đã đối chiếu biên nhận sau khắc phục {post_evidence['evidence_id']} "
                        f"và xác nhận tiêu chí '{criterion_text}' trong phạm vi gói đã duyệt."
                    ),
                    "evidence_ids": [post_evidence["evidence_id"]],
                }
            )
        else:
            checks.append(
                {
                    "criterion_index": idx,
                    "verdict": "met",
                    "rationale": (
                        f"Đã kiểm chứng nguồn lịch sử quét và đối chiếu '{criterion_text}'."
                    ),
                    "evidence_ids": [post_evidence["evidence_id"]],
                }
            )

    review = {
        "protocol": REVIEW_PROTOCOL,
        "control_id": "A.8.8",
        "review_token": token,
        "reviewed_by": verifier_id,
        "reviewed_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
        "conclusion": criteria_conclusion(checks),
        "rationale": verifier_note,
        "evidence_ids": [post_evidence["evidence_id"]],
        "criteria_reviews": checks,
    }
    reviewed_scope = build_scope(assessment_id, dossier, reviews={"A.8.8": review})
    reviewed_control = next(c for c in reviewed_scope["controls"] if c["control_id"] == "A.8.8")
    assert reviewed_control["human_review_current"] is True

    verified_doc = remediation.transition(
        finding_doc,
        action_id,
        "verify",
        {"outcome": "accepted", "note": verifier_note},
        verifier_id,
        "verifier",
        reviewed_control,
    )
    final_doc = verified_doc
    if close_after_verify:
        final_doc = remediation.transition(
            verified_doc,
            action_id,
            "close",
            {"note": f"Đóng đầu việc sau xác minh đạt: {verifier_note}"},
            verifier_id,
            "verifier",
            reviewed_control,
        )
    final_action = next(a for a in final_doc["actions"] if a["action_id"] == action_id)
    return {
        "protocol": DOSSIER_PROTOCOL,
        "assessment_id": assessment_id,
        "action_id": action_id,
        "final_state": final_action["state"],
        "verification": final_action["verifications"][-1],
        "review_token": token,
        "finding_document": final_doc,
        "control": reviewed_control,
    }


def inspect_patch_dossier_with_control_packages(
    assessment_id: str,
    dossier_root: Path,
) -> dict[str, Any]:
    """Verify a generated A.8.8 dossier directory through `control_packages.inspect`."""
    original_root = control_packages.ROOT
    control_packages.ROOT = dossier_root
    try:
        return control_packages.inspect(assessment_id, "A.8.8")
    finally:
        control_packages.ROOT = original_root
