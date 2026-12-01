"""Evidence and rubric checks for the scoped A.8.8 research assessment."""

import hashlib
import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from evidence_collectors.a88_live_reads import ASSET, COMMANDS
from evidence_collectors.os_patch_preflight import instant

VERSION = "a88-collab-rubric-v1"
PROTOCOL = "a88-criterion-evidence-v1"
TRACE = "A88 CRITERIA REPORT "
RULE_TRACE = "A88 CRITERIA RUBRIC DECISION "
SCAN = "periodic_vulnerability_scan"
PATCH = "os_patch_verification"
CRITERIA = (SCAN, PATCH)
MISSING = "Insufficient Evidence"
PASS = "Compliant"
FAIL = "Non-Compliant"
REQUIRED = {
    SCAN: "Chính sách tần suất và bản ghi các kỳ cùng đích, phạm vi, thời điểm và nguồn cảnh báo phù hợp.",
    PATCH: "Mã VM và bản vá, kiểm kê trước, biên nhận có phê duyệt, đo lại cùng VM và trạng thái khởi động lại khi liên quan.",
}


class Proposal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    criterion_id: Literal["periodic_vulnerability_scan", "os_patch_verification"]
    conclusion: Literal["Compliant", "Non-Compliant", "Insufficient Evidence"]
    evidence_ids: list[str] = Field(max_length=32)


class Evaluation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    criteria: list[Proposal] = Field(min_length=2, max_length=2)


class SingleEvaluation(Evaluation):
    criteria: list[Proposal] = Field(min_length=1, max_length=1)


def _anchor(raw, source):
    timestamp = raw.get("observed_at") or raw.get("executed_at") or raw.get("effective_at")
    try:
        timestamp = instant(timestamp).isoformat()
    except (ValueError, OverflowError):
        timestamp = None
    return {"evidence_id": source["evidence_id"], "observed_at": timestamp,
            "source": source.get("source"), "sha256": source.get("sha256_hash")}


def _has_text(*values):
    return all(isinstance(value, str) and value.strip() for value in values)


def _time(value):
    try:
        return instant(value)
    except (ValueError, OverflowError) as exc:
        raise ValueError("Cần thời điểm ISO 8601 hợp lệ có múi giờ.") from exc


def _read_sources(sources, assessment, asset_id):
    baseline, live, typed = [], [], {name: [] for name in CRITERIA}
    for source in sources:
        try:
            raw = json.loads(source["content"])
            uploaded = source.get("source", "").startswith("upload-source://")
            if uploaded:
                raw = json.loads(raw["content"])
            if not isinstance(raw, dict) or raw.get("assessment_id") != assessment:
                continue
            if (uploaded and asset_id == ASSET and raw.get("container_id") == asset_id
                    and raw.get("control_id") == "A.8.8"
                    and raw.get("real_vulnerability_feed") is False
                    and raw.get("kind") in {"INITIAL_CONTAINER_INVENTORY_SYNTHETIC_ADVISORY",
                                            "CONTAINER_INVENTORY_SYNTHETIC_ADVISORY"}):
                baseline.append(_anchor(raw["raw_probe"], source))
            elif raw.get("asset_id") != asset_id:
                continue
            elif (asset_id == ASSET and raw.get("tool") in COMMANDS
                  and source.get("source") == f"a8-capture://{ASSET}/{raw['tool']}"
                  and hashlib.sha256(source["content"].encode()).hexdigest() == source.get("sha256_hash")):
                live.append(_anchor(raw, source))
            elif (raw.get("protocol") == PROTOCOL and raw.get("rubric_version") == VERSION
                  and raw.get("control_id") == "A.8.8" and raw.get("criterion_id") in typed
                  and uploaded):
                typed[raw["criterion_id"]].append((raw, _anchor(raw, source)))
        except (ValueError, TypeError, KeyError, AttributeError):
            continue
    return baseline, live, typed


def _scan(items):
    policies = [raw for raw, _ in items if raw.get("role") == "policy"]
    if len(policies) != 1:
        raise ValueError("Cần đúng một chính sách có hiệu lực và phạm vi kiểm tra rõ ràng.")
    policy = policies[0]
    due = policy.get("due_at")
    if (not _has_text(policy.get("scope"), policy.get("feed"), policy.get("scanner"))
            or not isinstance(due, list) or not 2 <= len(due) <= 12):
        raise ValueError("Cần chính sách nêu phạm vi, công cụ, nguồn cảnh báo và ít nhất hai kỳ.")
    periods = [_time(value) for value in due]
    closes = _time(policy.get("period_end"))
    if (periods != sorted(set(periods)) or closes <= periods[-1]
            or _time(policy.get("effective_at")) > periods[0]):
        raise ValueError("Kỳ kiểm tra hoặc hiệu lực của chính sách cần được đối chiếu lại.")
    by_period = {}
    for raw, _ in items:
        if raw.get("role") != "history":
            continue
        period, observed = _time(raw.get("due_at")), _time(raw.get("observed_at"))
        if (period not in periods or period in by_period
                or any(raw.get(key) != policy[key] for key in ("scope", "scanner", "feed"))
                or raw.get("is_simulated") is not False
                or not _has_text(raw.get("tool_version"), raw.get("feed_version"), raw.get("result_reference"))
                or raw.get("outcome") not in ("completed", "missed", "failed")):
            raise ValueError("Bản ghi kỳ kiểm tra bị trùng, mâu thuẫn hoặc thiếu dữ kiện phù hợp.")
        index = periods.index(period)
        end = periods[index + 1] if index + 1 < len(periods) else closes
        timely = period <= observed < end if raw["outcome"] == "completed" else observed >= end
        if not timely:
            raise ValueError("Thời điểm bản ghi chưa chứng minh kết quả của kỳ tương ứng.")
        by_period[period] = raw["outcome"]
    if by_period.keys() != set(periods):
        raise ValueError("Còn thiếu bản ghi gốc cho một hoặc nhiều kỳ theo chính sách.")
    passed = all(value == "completed" for value in by_period.values())
    return passed, (f"Đã đối chiếu {len(periods)} kỳ cùng phạm vi theo chính sách."
                    if passed else "Lịch sử đầy đủ ghi nhận kỳ bị bỏ lỡ hoặc kiểm tra thất bại.")


def _patch_observation(items, asset_id):
    def only(role):
        matches = [(raw, anchor) for raw, anchor in items if raw.get("role") == role]
        return matches[0] if len(matches) == 1 else ({}, {})

    receipt, receipt_source = only("execution")
    after, after_source = only("after")
    receipt_status = receipt.get("status")
    patch_present = after.get("patch_present")
    return {
        "execution_receipt": {
            "evidence_id": receipt_source.get("evidence_id"),
            "status": receipt_status if receipt_status in ("succeeded", "failed") else None,
        } if receipt_source else None,
        "after_measurement": {
            "evidence_id": after_source["evidence_id"],
            "patch_present": patch_present if type(patch_present) is bool else None,
            "reboot_state": after.get("reboot_state") if after.get("reboot_state") in
            ("completed", "not_required", "pending") else None,
            "health": after.get("health") if after.get("health") in ("ok", "failed") else None,
        } if after_source else None,
        "measurement_validity": {"status": "unverified", "target_vm": asset_id},
    }


def _patch(items, vm_configured, observation):
    rows = {raw.get("role"): raw for raw, _ in items}
    if not vm_configured or set(rows) != {"before", "execution", "after"} or len(items) != 3:
        raise ValueError("Cần VM đúng phạm vi và ba bản ghi riêng gồm đo trước, thực thi và đo lại.")
    before, execution, after = (rows[key] for key in ("before", "execution", "after"))
    for field in ("patch_id", "os_family"):
        if not _has_text(before.get(field)) or any(raw.get(field) != before[field] for raw in rows.values()):
            raise ValueError("Mã bản vá hoặc hệ điều hành giữa các nguồn không khớp.")
    if (not _has_text(execution.get("approval_reference"), before.get("os_build"), after.get("os_build"))
            or type(before.get("patch_present")) is not bool or type(after.get("patch_present")) is not bool
            or execution.get("status") not in ("succeeded", "failed")):
        raise ValueError("Thiếu dữ kiện kiểm kê hoặc biên nhận của bản vá được duyệt.")
    if not (_time(before.get("observed_at")) <= _time(execution.get("approved_at"))
            <= _time(execution.get("executed_at")) < _time(after.get("observed_at"))):
        raise ValueError("Thứ tự đo trước, duyệt, áp dụng và đo lại chưa khớp.")
    reboot = after.get("reboot_state")
    if (reboot not in ("completed", "not_required", "pending")
            or (reboot == "not_required" and not _has_text(after.get("reboot_reason")))
            or after.get("health") not in ("ok", "failed")):
        raise ValueError("Thiếu căn cứ về khởi động lại hoặc tình trạng máy sau vá.")
    if before["patch_present"] or (execution["status"] == "failed" and after["patch_present"]):
        raise ValueError("Hiện trạng và biên nhận cần được đối chiếu trước khi đánh giá lần vá này.")
    observation["measurement_validity"].update(
        status="verified", same_vm=True, patch_id=after["patch_id"], same_patch=True,
        observed_at=_time(after["observed_at"]).isoformat(), after_execution=True,
    )
    if not after["patch_present"]:
        return False, "Phép đo sau hợp lệ xác nhận bản vá vẫn vắng mặt trên cùng VM."
    passed = execution["status"] == "succeeded" and reboot != "pending" and after["health"] == "ok"
    return passed, ("Đo lại xác nhận bản vá có mặt và máy hoạt động trên cùng VM."
                    if passed else "Hồ sơ đủ nguồn ghi nhận lần vá chưa đáp ứng phép kiểm sau vá.")


def findings(sources, assessment, *, vm_asset=None):
    asset_id = vm_asset or ASSET
    baseline, live, typed = _read_sources(sources, assessment, asset_id)
    rows = []
    for criterion, context in ((SCAN, baseline), (PATCH, live)):
        items = typed[criterion]
        anchors = [anchor for _, anchor in items] or context
        patch_evidence = _patch_observation(items, asset_id) if criterion == PATCH else None
        try:
            if not items:
                detail = ("Chỉ có bản kiểm kê container dùng nguồn cảnh báo mô phỏng."
                          if context and criterion == SCAN else
                          "Phép đọc cho biết hiện trạng container Debian." if context else
                          "Chưa có nguồn đúng phạm vi của tiêu chí trong lượt này.")
                raise ValueError(detail)
            hashes = {anchor["sha256"] for anchor in anchors}
            if None in hashes or len(hashes) != len(anchors):
                raise ValueError("Các bản ghi bắt buộc cần nguồn gốc riêng. Đã phát hiện trùng SHA-256.")
            passed, reason = (_patch(items, bool(vm_asset), patch_evidence) if patch_evidence is not None
                              else _scan(items))
            conclusion, missing = (PASS if passed else FAIL), []
        except ValueError as exc:
            conclusion, reason, missing = MISSING, str(exc), [REQUIRED[criterion]]
        except TypeError:
            conclusion, reason, missing = MISSING, "Trường dữ liệu của nguồn có kiểu không hợp lệ.", [REQUIRED[criterion]]
        row = {"criterion_id": criterion, "conclusion": conclusion, "rationale": reason,
               "evidence_ids": [anchor["evidence_id"] for anchor in anchors],
               "missing_evidence": missing, "sources": anchors}
        if patch_evidence is not None:
            row["patch_evidence"] = patch_evidence
        rows.append(row)
    return {"rubric_version": VERSION, "asset_id": asset_id, "criteria": rows}


def proposal_errors(rows, payload, schema):
    """Check each proposal against the same run's scoped, criterion-specific observations."""
    try:
        proposals = schema.model_validate_json(payload).criteria
    except ValidationError:
        proposals, schema_error = [], True
    else:
        schema_error = {proposal.criterion_id for proposal in proposals} != {row["criterion_id"] for row in rows}
    proposed = {row.criterion_id: row for row in proposals}
    errors = {}
    for row in rows:
        candidate = proposed.get(row["criterion_id"])
        error = None
        if schema_error:
            error = "invalid_criterion_schema"
        elif len(candidate.evidence_ids) != len(set(candidate.evidence_ids)) or (
            set(candidate.evidence_ids) != set(row["evidence_ids"])
        ):
            error = "criterion_citation_mismatch"
        elif candidate.conclusion != row["conclusion"]:
            error = "criterion_rubric_mismatch"
        if error:
            errors[row["criterion_id"]] = error
    return errors


def aggregate(rows):
    statuses = [row["conclusion"] for row in rows]
    if any(status in (None, MISSING) for status in statuses):
        return MISSING
    return {2: PASS, 1: "Partially Compliant", 0: FAIL}[statuses.count(PASS)]


def saved_report(audit_trail):
    """Read the typed report from the immutable evaluation trace. Legacy rows have no event."""
    for entry in audit_trail or ():
        if isinstance(entry, str) and entry.startswith(TRACE):
            return json.loads(entry[len(TRACE):])
    return None
