"""Helpers to extract problematic_ids and source_locations across A.6, A.7, A.8."""

from __future__ import annotations

import json
from typing import Any

from agent_core.control_matrix import TRACE as CONTROL_RECORD_TRACE_PREFIX

_GROUP_LABELS = {
    "A.5": "A.5 (Tổ chức)",
    "A.6": "A.6 (Con người)",
    "A.7": "A.7 (Vật lý)",
    "A.8": "A.8 (Công nghệ)",
}


def control_group_label(control_id: str) -> str:
    """Return human-readable ISO Annex A group label for a control ID."""
    prefix = control_id.rsplit(".", 1)[0] if "." in str(control_id) else str(control_id)
    return _GROUP_LABELS.get(prefix, prefix or "Khác")


def format_location(loc: Any) -> str:
    """Format a located_reader coordinate dictionary concisely in Vietnamese."""
    if isinstance(loc, str):
        return loc
    if not isinstance(loc, dict) or not loc:
        return "Không có tọa độ"
    if "sheet" in loc and "cell" in loc:
        return f"Sheet {loc['sheet']}!{loc['cell']}"
    if "line_end" in loc and "column" in loc:
        return f"Dòng {loc['line_end']}, Cột {loc['column']}"
    if "json_pointer" in loc:
        return f"JSON {loc['json_pointer'] or '/'}"
    if "page" in loc:
        return f"Trang {loc['page']}"
    if "paragraph" in loc:
        return f"Đoạn {loc['paragraph']}"
    if "table" in loc and "row" in loc and "column" in loc:
        return f"Bảng {loc['table']} (Dòng {loc['row']}, Cột {loc['column']})"
    if "line" in loc:
        return f"Dòng {loc['line']}"
    return json.dumps(loc, ensure_ascii=False, sort_keys=True)


def extract_latest_control_record_report(audit_trail: list[Any] | None) -> dict[str, Any] | None:
    """Extract the most recent CONTROL_RECORD_REPORT payload from an audit trail."""
    for event in reversed(audit_trail or []):
        if isinstance(event, str) and event.startswith(CONTROL_RECORD_TRACE_PREFIX):
            try:
                parsed = json.loads(event[len(CONTROL_RECORD_TRACE_PREFIX) :])
            except (ValueError, TypeError):
                continue
            if isinstance(parsed, dict):
                return parsed
    return None


def extract_problematic_ids_from_report(
    control_record_report: dict[str, Any] | None,
) -> tuple[list[str], list[dict[str, Any]]]:
    """Extract flattened problematic_ids and per-criterion breakdown from control_record_report."""
    if not isinstance(control_record_report, dict):
        return [], []
    seen_ids: dict[str, None] = {}
    details: list[dict[str, Any]] = []
    for criterion in control_record_report.get("criteria") or []:
        if not isinstance(criterion, dict):
            continue
        for obs in criterion.get("observations") or []:
            if not isinstance(obs, dict):
                continue
            raw_ids = obs.get("problematic_ids") or []
            clean_ids = [str(item).strip() for item in raw_ids if str(item).strip()]
            if not clean_ids:
                continue
            for item in clean_ids:
                seen_ids.setdefault(item, None)
            details.append(
                {
                    "criterion_id": criterion.get("criterion_id"),
                    "description": criterion.get("description"),
                    "evidence_id": obs.get("evidence_id"),
                    "fields": list(obs.get("fields") or []),
                    "problematic_ids": clean_ids,
                }
            )
    return list(seen_ids), details


def _parse_json_dict(raw: Any) -> dict[str, Any] | None:
    if isinstance(raw, dict):
        return raw
    if not isinstance(raw, str) or not raw.strip():
        return None
    try:
        parsed = json.loads(raw)
    except (ValueError, TypeError):
        return None
    return parsed if isinstance(parsed, dict) else None


def extract_source_locations_from_evidence_text(
    evidence_id: str,
    extracted_text: str | None,
    *,
    fallback_file: str | None = None,
    max_locations: int = 25,
) -> list[dict[str, Any]]:
    """Extract bounded source coordinate entries from stored evidence extracted_text."""
    payload = _parse_json_dict(extracted_text)
    if not payload:
        return []
    file_name = str(payload.get("file") or fallback_file or "")
    collected: list[dict[str, Any]] = []

    loc_block = payload.get("source_locations")
    if isinstance(loc_block, dict) and isinstance(loc_block.get("entries"), list):
        raw_entries = [entry for entry in loc_block["entries"] if isinstance(entry, dict)]
        non_empty = [entry for entry in raw_entries if str(entry.get("value", "")).strip()]
        chosen = non_empty if non_empty else raw_entries
        for entry in chosen[:max_locations]:
            loc = entry.get("location")
            collected.append(
                {
                    "evidence_id": evidence_id,
                    "file": file_name,
                    "location": loc,
                    "location_label": format_location(loc),
                    "preview": str(entry.get("value", ""))[:120],
                }
            )

    record_packet = (
        payload
        if payload.get("protocol") == "control-record-evidence-v1"
        else _parse_json_dict(payload.get("content"))
    )
    if record_packet and isinstance(record_packet.get("record_rows"), list):
        for idx, row in enumerate(record_packet["record_rows"]):
            if len(collected) >= max_locations:
                break
            if not isinstance(row, dict):
                continue
            loc = row.get("source_location") or row.get("location")
            if loc is None:
                continue
            preview_obj = {
                key: row[key]
                for key in ("subject_id", "asset_id", "site_id", "inspection_id", "field", "value")
                if key in row
            }
            preview = (
                json.dumps(preview_obj, ensure_ascii=False)
                if preview_obj
                else f"record_rows[{idx}]"
            )[:120]
            collected.append(
                {
                    "evidence_id": evidence_id,
                    "file": file_name,
                    "location": loc,
                    "location_label": format_location(loc),
                    "preview": preview,
                }
            )
    return collected[:max_locations]


def _normalize_location_item(item: Any) -> dict[str, Any] | None:
    if not isinstance(item, dict):
        return None
    loc = item.get("location")
    label = str(item.get("location_label") or "").strip() or format_location(loc)
    return {
        "evidence_id": str(item.get("evidence_id") or ""),
        "file": str(item.get("file") or ""),
        "location": loc,
        "location_label": label,
        "preview": str(item.get("preview") or "")[:120],
    }


def normalize_row_trace_details(
    row: dict[str, Any],
) -> tuple[list[str], list[dict[str, Any]], list[dict[str, Any]]]:
    """Normalize problematic_ids, problematic_details, and source_locations for a report row."""
    raw_doc = row.get("document")
    doc: dict[str, Any] = raw_doc if isinstance(raw_doc, dict) else {}
    record_report = row.get("control_record_report") or doc.get("control_record_report")
    extracted_ids, extracted_details = extract_problematic_ids_from_report(record_report)

    seen_ids: dict[str, None] = {}
    for source_list in (row.get("problematic_ids"), doc.get("problematic_ids"), extracted_ids):
        for item in source_list or []:
            text_id = str(item).strip()
            if text_id:
                seen_ids.setdefault(text_id, None)

    details: list[dict[str, Any]] = []
    for source_details in (
        row.get("problematic_details"),
        doc.get("problematic_details"),
        extracted_details,
    ):
        if source_details:
            details = [dict(entry) for entry in source_details if isinstance(entry, dict)]
            break

    locations: list[dict[str, Any]] = []
    seen_loc_keys: set[tuple[str, str, str]] = set()
    for raw_list in (row.get("source_locations"), doc.get("source_locations")):
        for raw_item in raw_list or []:
            normalized = _normalize_location_item(raw_item)
            if not normalized:
                continue
            dedupe_key = (
                normalized["evidence_id"],
                normalized["file"],
                normalized["location_label"],
            )
            if dedupe_key in seen_loc_keys:
                continue
            seen_loc_keys.add(dedupe_key)
            locations.append(normalized)

    return list(seen_ids), details, locations


def collect_detail_rows(report: dict[str, Any]) -> list[dict[str, Any]]:
    """Collect normalized per-row details for XLSX/PDF/HTML export across A.6, A.7, A.8."""
    rows: list[dict[str, Any]] = []
    covered_controls: set[str] = set()

    def append_rows_for_entry(
        *,
        control_id: str,
        finding_id: str,
        prob_ids: list[str],
        prob_details: list[dict[str, Any]],
        locations: list[dict[str, Any]],
    ) -> None:
        if not prob_ids and not locations:
            return
        covered_controls.add(control_id)
        group = control_group_label(control_id)
        criterion_pairs: list[tuple[str, str]] = []
        if prob_details:
            for item in prob_details:
                crit = str(item.get("criterion_id") or "")
                ids_text = ", ".join(
                    str(x) for x in (item.get("problematic_ids") or []) if str(x).strip()
                )
                if ids_text:
                    criterion_pairs.append((crit, ids_text))
        elif prob_ids:
            criterion_pairs.append(("", ", ".join(prob_ids)))

        if locations and criterion_pairs:
            for crit, ids_text in criterion_pairs:
                for loc in locations:
                    rows.append(
                        {
                            "group": group,
                            "control_id": control_id,
                            "finding_id": finding_id,
                            "criterion_id": crit,
                            "problematic_ids_text": ids_text,
                            "evidence_id": loc["evidence_id"],
                            "file": loc["file"],
                            "location_label": loc["location_label"],
                            "preview": loc["preview"],
                        }
                    )
        elif criterion_pairs:
            for crit, ids_text in criterion_pairs:
                rows.append(
                    {
                        "group": group,
                        "control_id": control_id,
                        "finding_id": finding_id,
                        "criterion_id": crit,
                        "problematic_ids_text": ids_text,
                        "evidence_id": "",
                        "file": "",
                        "location_label": "",
                        "preview": "",
                    }
                )
        else:
            for loc in locations:
                rows.append(
                    {
                        "group": group,
                        "control_id": control_id,
                        "finding_id": finding_id,
                        "criterion_id": "",
                        "problematic_ids_text": "",
                        "evidence_id": loc["evidence_id"],
                        "file": loc["file"],
                        "location_label": loc["location_label"],
                        "preview": loc["preview"],
                    }
                )

    for record in report.get("records") or []:
        doc = record.get("document") if isinstance(record.get("document"), dict) else {}
        control_id = str(doc.get("control_id") or record.get("control_id") or "")
        finding_id = str(record.get("record_id") or doc.get("finding_id") or "")
        prob_ids, prob_details, locations = normalize_row_trace_details(record)
        append_rows_for_entry(
            control_id=control_id,
            finding_id=finding_id,
            prob_ids=prob_ids,
            prob_details=prob_details,
            locations=locations,
        )

    for entry in report.get("control_details") or []:
        if not isinstance(entry, dict):
            continue
        control_id = str(entry.get("control_id") or "")
        if not control_id or control_id in covered_controls:
            continue
        prob_ids, prob_details, locations = normalize_row_trace_details(entry)
        append_rows_for_entry(
            control_id=control_id,
            finding_id="",
            prob_ids=prob_ids,
            prob_details=prob_details,
            locations=locations,
        )

    return rows
