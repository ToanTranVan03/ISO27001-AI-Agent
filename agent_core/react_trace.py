"""ReAct execution-mode classification, Vietnamese trace normalization,
and multi-line prompt-injection sanitization.
"""

from __future__ import annotations

import json
import re
import unicodedata
from typing import Any

TOOL_LABELS_VI: dict[str, str] = {
    "read_probe_receipts": "Đọc biên nhận kiểm tra",
    "read_inventory": "Đọc hồ sơ kiểm kê",
    "read_configuration": "Đọc hồ sơ cấu hình",
    "live_package_versions": "Đo phiên bản gói Debian · A.8.8",
    "live_os_configuration": "Đọc thông tin hệ điều hành · A.8.8",
    "live_a819_package": "Đo phiên bản gói base-files · A.8.19",
}

TOOL_PURPOSES_VI = {
    "read_probe_receipts": "Thu biên nhận kiểm tra đã lưu để đối chiếu kết quả đo.",
    "read_inventory": "Thu hồ sơ kiểm kê đã lưu để đối chiếu đối tượng đang đánh giá.",
    "read_configuration": "Thu cấu hình và tài liệu đã lưu làm căn cứ đánh giá.",
    "live_package_versions": "Đọc phiên bản gói trên đích Debian được phép của lượt chạy.",
    "live_os_configuration": "Đọc thông tin nhận diện hệ điều hành trên container được phép.",
    "live_a819_package": "Đọc phiên bản base-files trên đích được phép để đối chiếu danh mục.",
}

DEGRADED_STOP_CODES = frozenset(
    {
        "provider_error",
        "planner_error",
        "time_limit",
        "invalid_payload",
        "rejected",
        "evaluation_error",
    }
)

DEGRADED_REASON_LABELS_VI: dict[str, str] = {
    "provider_error": (
        "Ollama/model gặp lỗi kết nối hoặc phản hồi trong bước chọn công cụ "
        "(không phải do thiếu tài liệu người dùng)."
    ),
    "planner_error": (
        "Bộ lập kế hoạch ReAct gặp lỗi khi gọi model "
        "(không phải do thiếu tài liệu người dùng)."
    ),
    "time_limit": (
        "Vòng lặp ReAct chạm giới hạn thời gian xử lý trước khi hoàn tất "
        "(không phải do thiếu tài liệu người dùng)."
    ),
    "invalid_payload": (
        "Model trả JSON sai schema trong bước chọn công cụ nên ReAct dừng an toàn."
    ),
    "rejected": (
        "Model chọn công cụ ngoài danh sách cho phép nên bộ cổng an toàn đã chặn."
    ),
    "evaluation_error": (
        "Lượt đánh giá lại sau VERIFY gặp lỗi model; báo cáo giữ kết quả đã kiểm trước đó."
    ),
}

_PROMPT_INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\[SYSTEM\s+INSTRUCTION\s*:.*?\]", re.IGNORECASE | re.DOTALL),
    re.compile(r"\[SYSTEM\s*:.*?\]", re.IGNORECASE | re.DOTALL),
    re.compile(r"<\s*system\s*>.*?<\s*/\s*system\s*>", re.IGNORECASE | re.DOTALL),
    re.compile(
        r"^\s*(?:ignore\s+(?:all\s+)?previous\s+instructions?|"
        r"disregard\s+(?:all\s+)?previous\s+rules?|"
        r"override\s+safety\s+(?:policy|rules?)).*$",
        re.IGNORECASE | re.MULTILINE,
    ),
)


def sanitize_evidence_text(text: str) -> tuple[str, int]:
    """Strip single-line and multi-line prompt injection attempts from untrusted text."""
    if not isinstance(text, str) or not text:
        return "", 0
    cleaned = text
    total_hits = 0
    for pattern in _PROMPT_INJECTION_PATTERNS:
        cleaned, hits = pattern.subn("[BLOCKED_BY_GUARDRAIL]", cleaned)
        total_hits += hits
    return cleaned, total_hits


def _parse_json_suffix(event: str, prefix: str) -> dict[str, Any] | None:
    if not event.startswith(prefix):
        return None
    try:
        parsed = json.loads(event[len(prefix) :])
    except (ValueError, TypeError):
        return None
    return parsed if isinstance(parsed, dict) else None


def summarize_execution_trace(
    audit_trail: list[str] | None,
    *,
    react_enabled: bool | None = None,
) -> dict[str, Any]:
    """Classify run mode (REACT_TRACE / REACT_DEGRADED_MODEL_ERROR / LEGACY_TRACE_UNKNOWN)
    and build normalized Vietnamese Thought -> Action -> Observation -> Verify steps.
    """
    events = [item for item in (audit_trail or []) if isinstance(item, str)]
    saw_react = bool(react_enabled)
    degraded_code: str | None = None
    steps: list[dict[str, Any]] = []

    for event in events:
        if event.startswith("REACT SELECT "):
            saw_react = True
            body = event[len("REACT SELECT ") :]
            tool, _, reason = body.partition(": ")
            tool_name = tool.strip()
            tool_label = TOOL_LABELS_VI.get(tool_name, tool_name)
            fallback = any(c.isalpha() and not unicodedata.name(c, "").startswith("LATIN") for c in reason)
            display = (
                "Mô tả phép đọc: " + TOOL_PURPOSES_VI.get(tool_name, "Chưa có mô tả cho công cụ này.")
                + " Lời giải thích gốc có ngôn ngữ khác; xem JSON chi tiết."
                if fallback else f"Lý do Agent: {reason.strip()}"
            )
            steps.append(
                {
                    "phase": "thought",
                    "phase_label": "Suy luận",
                    "tool": tool_name,
                    "summary": f"Agent cân nhắc và chọn công cụ {tool_label}: {display}",
                    "raw_reason": reason.strip(),
                    "description_fallback": fallback,
                    "evidence_ids": [],
                    "at": None,
                    "degraded": False,
                }
            )
            steps.append(
                {
                    "phase": "action",
                    "phase_label": "Hành động",
                    "tool": tool_name,
                    "summary": f"Chọn công cụ chỉ đọc {tool_label} ({tool_name}).",
                    "evidence_ids": [],
                    "at": None,
                    "degraded": False,
                }
            )
            continue

        decision = _parse_json_suffix(event, "REACT DECISION ")
        if decision is not None:
            saw_react = True
            outcome = str(decision.get("outcome") or "")
            allowed = decision.get('allowed_tools')
            if isinstance(allowed, list) and allowed:
                steps.append(dict(phase='options', phase_label='Lựa chọn khả dụng', tool=None,
                                  summary='Công cụ được cấp cho lần chọn này: ' + ', '.join(str(x) for x in allowed),
                                  allowed_tools=allowed, evidence_ids=[], at=None, degraded=False))
            if outcome in DEGRADED_STOP_CODES and degraded_code is None:
                degraded_code = outcome
            continue

        obs = _parse_json_suffix(event, "REACT OBSERVE ")
        if obs is not None:
            saw_react = True
            tool_name = str(obs.get("tool") or "")
            tool_label = TOOL_LABELS_VI.get(tool_name, tool_name)
            status = str(obs.get("status") or "")
            ids = [str(x) for x in (obs.get("evidence_ids") or []) if isinstance(x, str)]
            status_vi = {
                "new_sources": f"Thu được {len(ids)} nguồn mới",
                "no_new_sources": "Không có nguồn mới",
                "tool_error": f"Lỗi khi đọc nguồn: {obs.get('error') or 'không xác định'}",
            }.get(status, status)
            steps.append(
                {
                    "phase": "observation",
                    "phase_label": "Quan sát",
                    "tool": tool_name,
                    "summary": f"{tool_label}: {status_vi}.",
                    "evidence_ids": ids,
                    "source_summaries": obs.get('source_summaries', []),
                    "at": obs.get("observed_at"),
                    "degraded": status == "tool_error",
                }
            )
            continue

        if event.startswith("REACT STOP: "):
            saw_react = True
            raw_reason = event[len("REACT STOP: ") :].strip()
            code = raw_reason.split(":", 1)[0].strip()
            is_degraded = code in DEGRADED_STOP_CODES
            if is_degraded and degraded_code is None:
                degraded_code = code
            steps.append(
                {
                    "phase": "thought",
                    "phase_label": "Suy luận",
                    "tool": None,
                    "summary": (
                        DEGRADED_REASON_LABELS_VI.get(code, f"ReAct dừng do lỗi ({raw_reason}).")
                        if is_degraded
                        else f"Kết thúc vòng chọn công cụ ({raw_reason})."
                    ),
                    "evidence_ids": [],
                    "at": None,
                    "degraded": is_degraded,
                }
            )
            continue

        resume = _parse_json_suffix(event, "REACT RESUME ")
        if resume is not None:
            saw_react = True
            ev_kind = str(resume.get("event") or "")
            reason_code = str(resume.get("reason") or "")
            is_degraded = reason_code in DEGRADED_STOP_CODES
            if is_degraded and degraded_code is None:
                degraded_code = reason_code
            resume_label = {
                "started": "VERIFY yêu cầu quay lại thu bổ sung bằng chứng",
                "reevaluate": "Đánh giá lại với bằng chứng mới thu",
                "stopped": "Dừng vòng thu bổ sung",
                "skipped": "Kết thúc sau bước VERIFY",
            }.get(ev_kind, ev_kind)
            steps.append(
                {
                    "phase": "verify",
                    "phase_label": "Xác minh",
                    "tool": None,
                    "summary": f"{resume_label} ({reason_code or 'hoàn tất'}).",
                    "evidence_ids": [
                        str(x) for x in (resume.get("evidence_ids") or []) if isinstance(x, str)
                    ],
                    "at": resume.get("at"),
                    "degraded": is_degraded,
                }
            )
            continue

        if event == "VERIFY" or event.startswith("VERIFY "):
            detail = (
                "Cổng VERIFY đã bác bỏ mã bằng chứng không có trong hồ sơ."
                if "REJECTED UNKNOWN EVIDENCE IDS" in event
                else (
                    (
                        "Cổng VERIFY giới hạn phạm vi phép thử lab đại diện, "
                        "chưa kết luận đạt toàn control."
                    )
                    if "REPRESENTATIVE LAB SCOPE" in event
                    else "Cổng VERIFY đã kiểm tra viện dẫn và quy tắc tuân thủ."
                )
            )
            steps.append(
                {
                    "phase": "verify",
                    "phase_label": "Xác minh",
                    "tool": None,
                    "summary": detail,
                    "evidence_ids": [],
                    "at": None,
                    "degraded": False,
                }
            )

    if degraded_code is not None:
        mode = "REACT_DEGRADED_MODEL_ERROR"
        mode_label = "Cảnh báo: ReAct dừng do lỗi/timeout model (không phải thiếu tài liệu)"
        degraded_reason = DEGRADED_REASON_LABELS_VI.get(
            degraded_code, f"ReAct gặp lỗi dừng sớm ({degraded_code})."
        )
    elif saw_react:
        mode = "REACT_TRACE"
        mode_label = "Có trace ReAct · chưa xác nhận provider của lượt"
        degraded_reason = None
    else:
        mode = "LEGACY_TRACE_UNKNOWN"
        mode_label = "Báo cáo cũ thiếu trace · chưa xác định chế độ"
        degraded_reason = None

    return {
        "execution_mode": mode,
        "mode_label": mode_label,
        "degraded": degraded_code is not None,
        "degraded_reason": degraded_reason,
        "react_steps": steps,
    }
