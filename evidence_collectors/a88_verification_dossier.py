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
    origin: str = "MOCK_TEST_ONLY_PATCH_DOSSIER — Hồ sơ vá trước-áp dụng-sau trên lab cô lập",
    reboot_state: str = "not_required",
    reboot_reason: str = (
        "Cập nhật thư viện người dùng zlib1g trong container cô lập; "
        "không thay đổi kernel và đã kiểm chứng runtime + healthcheck."
    ),
    extra_notes: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Write a complete before -> execution -> after dossier and validate via os_patch_preflight."""
    output_dir.mkdir(parents=True, exist_ok=True)
    common = {"is_synthetic": True, "value_origin": "SCRIPTED_FIXTURE_NOT_MEASURED", "asset_id": asset_id, "os_family": os_family, "patch_id": patch_id}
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
        if len(digest) != 64 or any(c not in '0123456789abcdefABCDEF' for c in digest) or digest in seen_hashes:
            raise ValueError(f"Kỳ quét #{idx} thiếu SHA-256 hợp lệ hoặc bị trùng bản ghi.")
        seen_hashes.add(digest)
        normalized_scans.append(
            {
                "period_label": str(scan.get("period_label") or f"period-{idx}"),
                "asset_id": asset_id,
                "observed_at": obs_str,
                "package_count": int(scan.get("package_count", 0)),
                "matched_advisories": int(scan.get("matched_advisories", 0)),
                "on_schedule": scan.get("on_schedule") is True,
                "sha256": digest,
            }
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    on_schedule_count = sum(1 for item in normalized_scans if item["on_schedule"])
    dossier: dict[str, Any] = {
        "protocol": DOSSIER_PROTOCOL,
        "kind": "a88_periodic_scan_history",
        "is_synthetic": True,
        "value_origin": "SCRIPTED_FIXTURE_NOT_MEASURED",
        "source_files_validated": False,
        "asset_id": asset_id,
        "cadence_policy": cadence_policy,
        "advisory_source": advisory_source,
        "is_simulated_advisory": is_simulated_advisory,
        "periodicity_scope_note": (
            "Dùng danh mục cảnh báo mô phỏng lab; cần ghép Debian Security Tracker "
            "khi đánh giá lỗ hổng thực tế."
            if is_simulated_advisory
            else "Tên nguồn do bên gọi cung cấp; fixture không đọc hoặc xác minh snapshot gốc."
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
