"""Deterministic, clearly labeled 56-control enterprise research evidence & SoA pack.

Never fabricates real operational signatures, real ISO certification, or expert labels.
Existing operator/lab manifests and files are preserved untouched by default.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from backend.review_criteria import PROTOCOL as REVIEW_PROTOCOL
from backend.review_criteria import conclusion as criteria_conclusion
from backend.scope56 import build_scope
from evidence_collectors import control_packages

PACK_PROTOCOL = "enterprise-56-research-pack-v1"
SIMULATED_ORIGIN = (
    "SIMULATED_ENTERPRISE_RESEARCH_PACK — Hồ sơ vận hành mô phỏng doanh nghiệp "
    "nghiên cứu (không phải dữ liệu tổ chức thật hoặc chứng nhận ISO)"
)

DEFAULT_ENTERPRISE_PROFILE: dict[str, Any] = {
    "enterprise_id": "SIM-ENT-ABC-50",
    "enterprise_name": "Công ty Cổ phần Công nghệ ABC (Mô phỏng nghiên cứu)",
    "headcount": 50,
    "departments": ["Nhân sự (HR)", "Kế toán", "Vận hành CNTT (IT/SOC)", "Phát triển Phần mềm"],
    "key_assets": {
        "core_server": "SRV-CORE-01",
        "lab_container": "08b11382ce92",
        "workstation_baseline": "PC-02",
        "offboarding_laptop": "LT-NV015",
    },
    "key_personnel_synthetic": {
        "offboarding_employee": "NV015",
        "it_owner": "IT-OPS-SIM",
        "hr_owner": "HR-LEAD-SIM",
        "isms_owner": "ISMS-LEAD-SIM",
    },
    "period": "2026-Q4",
    "is_simulated_research_data": True,
    "professional_confirmation": False,
    "certification_claim": False,
}

# Intentional mixed-state gaps for realistic assessment (never blindly all-compliant).
INTENTIONAL_GAP_CONTROLS: dict[str, dict[str, Any]] = {
    "A.6.3": {
        "scenario": "partial_training_coverage",
        "summary": (
            "Đào tạo nhận thức ATTT đạt 35/50 nhân sự mô phỏng trong kỳ 2026-Q4; "
            "15 nhân sự còn hạn hoàn thành và bài đánh giá nhận thức bổ sung."
        ),
        "verdict_hint": "not_met",
    },
    "A.6.5": {
        "scenario": "offboarding_access_and_asset_gap",
        "summary": (
            "Nhân sự mô phỏng NV015 (Phòng Kế toán) đã chấm dứt hợp đồng ngày 2026-11-20; "
            "checklist ghi nhận chưa thu hồi xong laptop LT-NV015 và còn phiên truy cập "
            "chờ khóa theo quy trình phê duyệt."
        ),
        "verdict_hint": "not_met",
    },
    "A.6.6": {
        "scenario": "partial_nda_signatures",
        "summary": (
            "45/50 nhân sự mô phỏng đã có bản NDA còn hiệu lực; 5 nhân sự mới tuyển đang "
            "chờ ký bổ sung (trạng thái chờ chưa tính là tuân thủ)."
        ),
        "verdict_hint": "not_met",
    },
    "A.8.5": {
        "scenario": "partial_mfa_enforcement",
        "summary": (
            "38/50 tài khoản nhân sự đã bật MFA; 12 tài khoản chưa hoàn tất đăng ký "
            "xác thực đa yếu tố trên hệ thống mô phỏng."
        ),
        "verdict_hint": "not_met",
    },
    "A.8.8": {
        "scenario": "pending_os_patch_verification",
        "summary": (
            "Kiểm kê gói trên tài sản lab 08b11382ce92 và 3/10 máy trạm mô phỏng "
            "(PC-03, PC-06, PC-09) ghi nhận gói cần cập nhật và chờ chu kỳ quét + xác minh sau vá."
        ),
        "verdict_hint": "not_met",
    },
    "A.8.9": {
        "scenario": "baseline_configuration_drift",
        "summary": (
            "Máy trạm mô phỏng PC-02 lệch 4/6 tiêu chí baseline cấu hình (tường lửa, "
            "thời gian khóa màn hình 30 phút thay vì 5 phút, mã hóa ổ đĩa, chính sách mật khẩu)."
        ),
        "verdict_hint": "not_met",
    },
}


def _slug(value: str) -> str:
    return value.lower().replace(".", "_").replace(" ", "_")


def _pillar_owner(control_id: str, profile: dict[str, Any]) -> str:
    personnel = profile["key_personnel_synthetic"]
    if control_id.startswith("A.6."):
        return str(personnel["hr_owner"])
    if control_id.startswith("A.7."):
        return str(personnel["isms_owner"])
    return str(personnel["it_owner"])


def build_control_artifacts(
    control: dict[str, Any],
    *,
    enterprise_profile: dict[str, Any] | None = None,
    observed_at: str = "2026-12-10T09:00:00+07:00",
) -> list[dict[str, Any]]:
    """Build deterministic, schema-valid simulated evidence artifacts for one control."""
    profile = enterprise_profile or DEFAULT_ENTERPRISE_PROFILE
    cid = str(control["control_id"])
    owner = _pillar_owner(cid, profile)
    gap = INTENTIONAL_GAP_CONTROLS.get(cid)
    criteria = [str(item) for item in control.get("pass_criteria", [])]
    expected_types = [str(item) for item in control.get("expected_evidence_types", [])]

    artifacts: list[dict[str, Any]] = []
    for index, evidence_type in enumerate(expected_types, start=1):
        filename = f"sim-{_slug(cid)}-{index:02d}-{_slug(evidence_type)}.json"
        observations = [
            {
                "criterion_index": c_idx,
                "criterion": criterion_text,
                "observed_state": (
                    "gap_detected_requires_remediation"
                    if gap is not None and c_idx == 0
                    else "recorded_in_simulated_enterprise_register"
                ),
                "evidence_detail": (
                    gap["summary"]
                    if gap is not None and c_idx == 0
                    else (
                        f"Bản ghi vận hành mô phỏng cho {cid} ({control['name']}) "
                        f"tại doanh nghiệp {profile['enterprise_id']} kỳ {profile['period']}: "
                        f"đối chiếu tiêu chí '{criterion_text}' qua nguồn {evidence_type} "
                        f"do {owner} cung cấp."
                    )
                ),
            }
            for c_idx, criterion_text in enumerate(criteria)
        ]
        document: dict[str, Any] = {
            "protocol": PACK_PROTOCOL,
            "is_simulated_research_data": True,
            "professional_confirmation": False,
            "certification_claim": False,
            "enterprise_id": profile["enterprise_id"],
            "enterprise_name": profile["enterprise_name"],
            "period": profile["period"],
            "control_id": cid,
            "control_name": control["name"],
            "group": control["group"],
            "objective": control["objective"],
            "evidence_type": evidence_type,
            "observed_at": observed_at,
            "responsible_role": owner,
            "related_assets": profile["key_assets"],
            "scenario_tag": gap["scenario"] if gap else "baseline_operational_record",
            "summary": (
                gap["summary"]
                if gap
                else (
                    f"Hồ sơ vận hành mô phỏng nhất quán cho {cid} — {control['name']}. "
                    f"Phạm vi: {profile['headcount']} nhân sự mô phỏng, tài sản trọng yếu "
                    f"{profile['key_assets']['core_server']} và "
                    f"{profile['key_assets']['workstation_baseline']}."
                )
            ),
            "criterion_observations": observations,
            "audit_disclaimer": (
                "Dữ liệu mô phỏng nghiên cứu có cấu trúc dùng kiểm thử luồng thu nhận, "
                "đánh giá và lập SoA 56 control; không thay thế bằng chứng vận hành thật "
                "hoặc kết luận chứng nhận ISO/IEC 27001:2022."
            ),
        }
        raw = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        digest = hashlib.sha256(raw).hexdigest()
        artifacts.append(
            {
                "file": filename,
                "evidence_type": evidence_type,
                "observed_at": observed_at,
                "origin": SIMULATED_ORIGIN,
                "note": (
                    f"Hồ sơ mô phỏng nghiên cứu cho {cid} ({evidence_type}) — "
                    f"kỳ {profile['period']}, không phải chứng nhận ISO."
                ),
                "sha256": digest,
                "raw_bytes": raw,
            }
        )
    return artifacts


def populate_56_manifests(
    assessment_id: str,
    *,
    root: Path | None = None,
    observed_at: str | None = None,
    preserve_existing: bool = True,
    include_controls: set[str] | None = None,
    enterprise_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Populate and inspect intake manifests for all 56 controls.

    When `preserve_existing=True` (default), any control whose `manifest.json`
    already lists at least one source is left completely untouched.
    """
    timestamp = observed_at or datetime.now(UTC).replace(microsecond=0).isoformat()
    if root is None:
        raise ValueError("Gói mô phỏng cần thư mục đầu ra riêng, không dùng kho đợt chính.")
    original_root = control_packages.ROOT
    if root is not None:
        control_packages.ROOT = root
    try:
        control_packages.prepare(assessment_id)
        controls = control_packages.controls()
        populated: list[str] = []
        preserved: list[str] = []
        inspected_summary: list[dict[str, Any]] = []
        total_issues: list[dict[str, Any]] = []

        for control in controls:
            cid = str(control["control_id"])
            if include_controls is not None and cid not in include_controls:
                continue
            folder = control_packages.directory(assessment_id, cid)
            manifest_path = folder / "manifest.json"
            existing = json.loads(manifest_path.read_text(encoding="utf-8"))
            existing_sources = existing.get("sources") if isinstance(existing, dict) else []

            if preserve_existing and existing_sources:
                preserved.append(cid)
            else:
                artifacts = build_control_artifacts(
                    control,
                    enterprise_profile=enterprise_profile,
                    observed_at=timestamp,
                )
                manifest_sources: list[dict[str, Any]] = []
                for item in artifacts:
                    target = folder / item["file"]
                    target.write_bytes(item["raw_bytes"])
                    manifest_sources.append(
                        {
                            "file": item["file"],
                            "evidence_type": item["evidence_type"],
                            "observed_at": item["observed_at"],
                            "origin": item["origin"],
                            "note": item["note"],
                            "sha256": item["sha256"],
                            "is_synthetic": True,
                        }
                    )
                manifest_payload = {"control_id": cid, "sources": manifest_sources, "is_synthetic": True, "scope": "SIMULATED_ENTERPRISE_RESEARCH_PACK"}
                manifest_path.write_text(
                    json.dumps(manifest_payload, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
                populated.append(cid)

            check = control_packages.inspect(assessment_id, cid)
            inspected_summary.append(
                {
                    "control_id": cid,
                    "item_count": len(check["items"]),
                    "evidence_ids": [item["evidence_id"] for item in check["items"]],
                    "issues": check["issues"],
                }
            )
            if check["issues"]:
                total_issues.append({"control_id": cid, "issues": check["issues"]})

        return {
            "protocol": PACK_PROTOCOL,
            "assessment_id": str(assessment_id),
            "root": str(control_packages.ROOT),
            "observed_at": timestamp,
            "preserve_existing": preserve_existing,
            "total_controls_checked": len(inspected_summary),
            "populated_controls": populated,
            "preserved_controls": preserved,
            "controls_with_valid_items": sum(
                1 for row in inspected_summary if row["item_count"] > 0
            ),
            "total_items": sum(int(row["item_count"]) for row in inspected_summary),
            "issue_count": len(total_issues),
            "issues": total_issues,
            "controls": inspected_summary,
            "note": (
                "Hoàn tất chuẩn bị và kiểm tra SHA-256 cho gói nguồn mô phỏng nghiên cứu; "
                "chưa phải kết luận tuân thủ hoặc chứng nhận ISO."
            ),
        }
    finally:
        control_packages.ROOT = original_root


def build_soa_decision_templates(
    controls: list[dict[str, Any]],
    *,
    owner: str = "ISMS-LEAD-SIM",
    due_date: str = "2026-12-31",
) -> dict[str, dict[str, Any]]:
    """Build complete SoA applicability decision records for all 56 controls."""
    decisions: dict[str, dict[str, Any]] = {}
    for control in controls:
        cid = str(control["control_id"])
        gap = INTENTIONAL_GAP_CONTROLS.get(cid)
        treatment = (
            f"Thực hiện kế hoạch khắc phục cho sai lệch mô phỏng ({gap['scenario']}) và thu lại "
            f"bằng chứng xác minh độc lập cho {cid}."
            if gap
            else (
                f"Duy trì kiểm soát định kỳ cho {cid} ({control['name']}) và rà soát "
                f"bằng chứng vận hành theo chu kỳ quý."
            )
        )
        decisions[cid] = {
            "is_synthetic": True, "decision_origin": "SCRIPTED_REHEARSAL",
            "applicable": True,
            "reason": (
                f"Áp dụng trong phạm vi ISMS 56 control của doanh nghiệp mô phỏng cho "
                f"{cid} ({control['group']})."
            ),
            "treatment": treatment,
            "treatment_owner": owner,
            "treatment_due": due_date,
            "verification_plan": (
                "Thu thập lại gói bằng chứng nguồn "
                f"({', '.join(control['expected_evidence_types'])}) "
                f"và thẩm định độc lập từng tiêu chí của {cid}."
            ),
            "recorded_by": owner,
        }
    return decisions


def build_rehearsal_criteria_reviews(
    scope_report: dict[str, Any],
    *,
    reviewer_id: str = "rehearsal-auditor-sim",
) -> dict[str, dict[str, Any]]:
    """Build criteria-level reviews bound to each control's current `review_token`.

    Used strictly for dry-run/rehearsal verification of the SoA approval pipeline.
    Never represents independent human expert evaluation for AC06 or AC13.
    """
    reviews: dict[str, dict[str, Any]] = {}
    for control in scope_report["controls"]:
        cid = str(control["control_id"])
        evidence_ids = [
            str(item["evidence_id"])
            for item in control.get("evidence", [])
            if item.get("source_quality", {}).get("usable") is not False
        ]
        gap = INTENTIONAL_GAP_CONTROLS.get(cid)
        checks: list[dict[str, Any]] = []
        for idx, criterion in enumerate(control["pass_criteria"]):
            if not evidence_ids:
                verdict = "unknown"
                cited: list[str] = []
                rationale = (
                    f"Chưa có bằng chứng nguồn hợp lệ để kết luận tiêu chí '{criterion}'."
                )
            elif gap is not None and idx == 0:
                verdict = "not_met"
                cited = evidence_ids[:1]
                rationale = (
                    f"Nguồn mô phỏng ghi nhận sai lệch cần khắc phục cho {cid}: {gap['summary']}"
                )
            else:
                verdict = "met"
                cited = evidence_ids[:1]
                rationale = (
                    f"Nguồn mô phỏng đáp ứng cấu trúc đối chiếu cho tiêu chí '{criterion}' "
                    f"trong phạm vi diễn tập SoA."
                )
            checks.append(
                {
                    "criterion_index": idx,
                    "verdict": verdict,
                    "rationale": rationale,
                    "evidence_ids": cited,
                }
            )
        concluded = criteria_conclusion(checks)
        reviews[cid] = {
            "is_synthetic": True, "review_origin": "SCRIPTED_REHEARSAL",
            "protocol": REVIEW_PROTOCOL,
            "control_id": cid,
            "review_token": control["review_token"],
            "reviewed_by": reviewer_id,
            "conclusion": concluded,
            "rationale": (
                f"Thẩm định diễn tập theo tiêu chí cho {cid} trên bộ nguồn mô phỏng hiện hành "
                f"(không thay thế chuyên gia độc lập)."
            ),
            "evidence_ids": evidence_ids,
            "criteria_reviews": checks,
        }
    return reviews


def verify_full56_soa_flow(
    assessment_id: str,
    *,
    root: Path | None = None,
    observed_at: str | None = None,
    preserve_existing: bool = True,
) -> dict[str, Any]:
    """Populate/inspect 56 packages and verify end-to-end SoA readiness without DB mutation."""
    pack_report = populate_56_manifests(
        assessment_id,
        root=root,
        observed_at=observed_at,
        preserve_existing=preserve_existing,
    )
    if root is None:
        raise ValueError("Gói mô phỏng cần thư mục đầu ra riêng, không dùng kho đợt chính.")
    original_root = control_packages.ROOT
    if root is not None:
        control_packages.ROOT = root
    try:
        controls_catalog = control_packages.controls()
        dossier_controls: list[dict[str, Any]] = []
        for control in controls_catalog:
            cid = str(control["control_id"])
            inspected = control_packages.inspect(assessment_id, cid)
            evidences = [
                {
                    "evidence_id": item["evidence_id"],
                    "evidence_type": item["evidence_type"],
                    "source": item["source"],
                    "sha256_hash": item["sha256_hash"],
                    "is_synthetic": True,
                    "evidence_origin": "SIMULATED_ENTERPRISE_RESEARCH_PACK",
                    "source_quality": {"usable": True},
                }
                for item in inspected["items"]
            ]
            dossier_controls.append(
                {
                    "control_id": cid,
                    "conclusion": (
                        "Non-Compliant" if cid in INTENTIONAL_GAP_CONTROLS else "Compliant"
                    ),
                    "assessment_state": "evaluated",
                    "workflow_status": "DONE",
                    "latest_evaluation_id": f"rehearsal-eval-{_slug(cid)}",
                    "evidence": evidences,
                    "evaluation_history": [],
                }
            )
    finally:
        control_packages.ROOT = original_root

    dossier = {"controls": dossier_controls, "company_snapshot_hash": f"sim-{assessment_id}"}
    decisions = build_soa_decision_templates(controls_catalog)
    before_reviews = build_scope(assessment_id, dossier, decisions=decisions)
    reviews = build_rehearsal_criteria_reviews(before_reviews)
    # Scripted templates must never count as authenticated decisions or reviews.
    ready_scope = build_scope(assessment_id, dossier)
    approved_scope = build_scope(assessment_id, dossier)
    for row in approved_scope['controls']:
        row['simulated_review'] = reviews[row['control_id']]
        row['simulated_applicability'] = decisions[row['control_id']]
        row['evaluation_origin'] = 'SCRIPTED_REHEARSAL'
    approved_scope["is_synthetic"] = True
    for row in approved_scope["controls"]:
        row["is_synthetic"] = True
    return {
        "scope_export": approved_scope,
        "simulated_reviews": reviews,
        "simulated_decisions": decisions,
        "pack": {
            "total_controls_checked": pack_report["total_controls_checked"],
            "populated_count": len(pack_report["populated_controls"]),
            "preserved_count": len(pack_report["preserved_controls"]),
            "controls_with_valid_items": pack_report["controls_with_valid_items"],
            "total_items": pack_report["total_items"],
            "issue_count": pack_report["issue_count"],
        },
        "soa_verification": {
            "scope_total": approved_scope["scope_total"],
            "usable_controls": approved_scope["acceptance"]["controls_with_usable_text_sources"],
            "applicability_recorded": approved_scope["acceptance"]["applicability_recorded"],
            "current_human_reviews": approved_scope["acceptance"][
                "controls_with_current_human_review"
            ],
            "ready_controls": approved_scope["soa"]["readiness"]["ready_controls"],
            "pending_controls": approved_scope["soa"]["pending_controls"],
            "approval_ready": ready_scope["soa"]["approval_ready"],
            "approval_status": approved_scope["soa"]["approval"],
            "soa_fingerprint": approved_scope["soa"]["fingerprint"],
            "conclusion_summary": approved_scope["conclusion_summary"],
        },
        "is_simulated_research_verification": True,
    }
