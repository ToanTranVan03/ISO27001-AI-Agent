"""Audit factual public control identifiers without importing restricted ISO text.

The command is offline. Original ISO Open Data and NIST workbook snapshots stay local;
the output contains selected version metadata, project identifiers and source row numbers.
It neither validates normative equivalence nor records an expert approval.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
VERSION = "ac03-public-reference-audit-v1"
STANDARD_REFERENCES = (
    "ISO/IEC 27001:2022",
    "ISO/IEC 27002:2022",
    "ISO/IEC 27007:2020",
)
ISO_DATASET_URL = "https://www.iso.org/open-data.html#iso_deliverables_metadata"
ISO_DOWNLOAD_URL = (
    "https://isopublicstorageprod.blob.core.windows.net/opendata/"
    "_latest/iso_deliverables_metadata/json/iso_deliverables_metadata.jsonl"
)
NIST_SOURCE_URL = "https://www.nist.gov/cyberframework/informative-references"
NIST_DOWNLOAD_URL = "https://csrc.nist.gov/extensions/nudp/services/json/csf/download?olirids=all"
CONTROL_LINE = re.compile(r"ISO/IEC 27001:2022:\s*(Annex A Controls:\s*|Control\s+)([5-8]\.\d+)")
SUBCATEGORY = re.compile(r"^([A-Z]{2}\.[A-Z]{2}-\d{2})\s*:")


def file_hash(path: Path, expected: str | None = None) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    actual = digest.hexdigest()
    if expected is not None:
        if not re.fullmatch(r"[a-fA-F0-9]{64}", expected) or actual != expected.lower():
            raise ValueError("SHA-256 đầu vào không khớp bản đã khóa.")
    return actual


def iso_versions(path: Path) -> list[dict[str, Any]]:
    """Whitelist metadata fields and resolve replacement IDs without changing the frozen edition."""
    records = {}
    fields = ("id", "reference", "edition", "publicationDate", "currentStage", "replacedBy")
    with path.open(encoding="utf8") as stream:
        for line in stream:
            row = json.loads(line)
            if isinstance(row, dict) and isinstance(row.get("id"), int):
                records[row["id"]] = {field: row.get(field) for field in fields}
    result = []
    for reference in STANDARD_REFERENCES:
        matches = [row for row in records.values() if row["reference"] == reference]
        if len(matches) != 1:
            raise ValueError("Thiếu hoặc trùng metadata đúng phiên bản: " + reference)
        selected = dict(matches[0])
        selected["iso_url"] = f"https://www.iso.org/standard/{selected['id']}.html"
        replacements = []
        for identifier in selected.get("replacedBy") or []:
            replacements.append(
                {"id": identifier, "metadata_found": identifier in records}
                | (records[identifier] if identifier in records else {})
            )
        selected["replacement_metadata"] = replacements
        selected["project_reference_retained"] = True
        selected["stage_code_source"] = "https://www.iso.org/stage-codes.html"
        selected["version_notice"] = (
            "PROJECT_REFERENCE_UNDER_REVISION"
            if selected["currentStage"] == 9092
            else "HISTORICAL_WITHDRAWN_REFERENCE_REQUIRES_REVIEW"
            if selected["currentStage"] == 9599
            else "PUBLISHED_REFERENCE_WITH_REPLACEMENT_LINK"
            if selected.get("replacedBy")
            else "PUBLISHED_REFERENCE"
        )
        result.append(selected)
    return result


def public_rows(path: Path) -> tuple[dict[str, list[dict[str, Any]]], dict[str, Any]]:
    """Extract explicit 2022 control IDs only; never copy descriptions or other standards' text."""
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        if "CSF 2.0" not in workbook.sheetnames or "Introduction" not in workbook.sheetnames:
            raise ValueError("Workbook không có cấu trúc CSF 2.0 được hỗ trợ.")
        intro = {
            str(row[0]): row[1] for row in workbook["Introduction"].iter_rows(values_only=True)
        }
        read_me = str(intro.get("Read Me", "")).casefold()
        if "user generated" not in read_me or "official nist publication" not in read_me:
            raise ValueError(
                "Thiếu thông tin phân biệt bản xuất công cụ với ấn phẩm NIST chính thức."
            )
        generated = intro.get("Generated Date")
        generated_value = (
            generated.isoformat() if isinstance(generated, datetime) else str(generated)
        )
        grouped: dict[str, dict[tuple[int, str], dict[str, Any]]] = {}
        other_editions = set()
        for number, row in enumerate(workbook["CSF 2.0"].iter_rows(values_only=True), 1):
            if len(row) < 5:
                continue
            subcategory = SUBCATEGORY.match(str(row[2] or ""))
            if not subcategory:
                continue
            for line in str(row[4] or "").splitlines():
                line = line.strip()
                edition = re.match(r"ISO/IEC 27001:(\d{4}):", line)
                if edition and edition[1] != "2022":
                    other_editions.add(edition[1])
                matched = CONTROL_LINE.fullmatch(line)
                if not matched:
                    continue
                control_id = "A." + matched[2]
                key = (number, subcategory[1])
                item = grouped.setdefault(control_id, {}).setdefault(
                    key,
                    {
                        "sheet": "CSF 2.0",
                        "row": number,
                        "csf_subcategory_id": subcategory[1],
                        "iso_reference": "ISO/IEC 27001:2022",
                        "control_id": control_id,
                        "reference_forms": [],
                    },
                )
                form = "annex_a_controls" if matched[1].startswith("Annex") else "control"
                if form not in item["reference_forms"]:
                    item["reference_forms"].append(form)
        return (
            {
                key: sorted(values.values(), key=lambda value: value["row"])
                for key, values in grouped.items()
            },
            {
                "sheet": "CSF 2.0",
                "export_kind": "USER_GENERATED_REFERENCE_TOOL_EXPORT",
                "official_nist_publication": False,
                "generated_at_as_recorded": generated_value,
                "generated_timezone": "not_recorded",
                "ignored_other_iso_27001_editions": sorted(other_editions),
            },
        )
    finally:
        workbook.close()


def audit(
    iso_jsonl: Path,
    nist_xlsx: Path,
    *,
    catalog_root: Path = ROOT / "configs",
    expected_iso_sha256: str | None = None,
    expected_nist_sha256: str | None = None,
    checked_at: str | None = None,
) -> dict[str, Any]:
    iso_sha = file_hash(iso_jsonl, expected_iso_sha256)
    nist_sha = file_hash(nist_xlsx, expected_nist_sha256)
    metadata = iso_versions(iso_jsonl)
    rows, export = public_rows(nist_xlsx)
    source_files = {}
    for name in ("controls.yaml", "criteria.yaml", "scenarios.yaml"):
        raw = (catalog_root / name).read_bytes().replace(b"\r\n", b"\n")
        source_files[name] = {"sha256_lf": hashlib.sha256(raw).hexdigest(), "data": json.loads(raw)}
    controls = source_files["controls.yaml"]["data"]
    criteria = source_files["criteria.yaml"]["data"]
    scenarios = source_files["scenarios.yaml"]["data"]
    control_ids = [row["id"] for row in controls]
    criterion_ids = [row["id"] for row in criteria]
    scenario_ids = [row["id"] for row in scenarios]
    if len(control_ids) != 26 or len(set(control_ids)) != 26:
        raise ValueError("Danh mục dự án cần đúng 26 mã kiểm soát không trùng.")
    if any(not re.fullmatch(r"A\.[5-8]\.\d+", value) for value in control_ids):
        raise ValueError("Mã kiểm soát dự án không hợp lệ.")
    if len(criterion_ids) != len(set(criterion_ids)) or len(scenario_ids) != 20:
        raise ValueError("Mã tiêu chí phải riêng biệt và cần đủ 20 họ kịch bản.")
    if len(scenario_ids) != len(set(scenario_ids)):
        raise ValueError("Mã kịch bản bị trùng.")
    if any(set(row["control_ids"]) - set(control_ids) for row in criteria):
        raise ValueError("Tiêu chí viện dẫn mã kiểm soát không có trong danh mục.")
    if any(row["source_ref"]["reference"] not in row["control_ids"] for row in criteria):
        raise ValueError("Mã nguồn tham chiếu rubric không khớp mã kiểm soát của tiêu chí.")
    if any(set(row["criterion_ids"]) - set(criterion_ids) for row in scenarios):
        raise ValueError("Kịch bản viện dẫn tiêu chí không có trong danh mục.")
    mappings = []
    for control_id in control_ids:
        related = [row for row in criteria if control_id in row["control_ids"]]
        related_ids = {row["id"] for row in related}
        references = rows.get(control_id, [])
        mappings.append(
            {
                "control_id": control_id,
                "criterion_ids": sorted(related_ids),
                "scenario_ids": sorted(
                    row["id"] for row in scenarios if related_ids.intersection(row["criterion_ids"])
                ),
                "rubric_sources": [
                    {
                        "criterion_id": row["id"],
                        "version": row["version"],
                        "source_type": row["source_ref"]["source_type"],
                        "reference": row["source_ref"]["reference"],
                    }
                    for row in related
                ],
                "public_identifier_references": references,
                "status": "PUBLIC_IDENTIFIER_REFERENCED"
                if references
                else "NO_PUBLIC_IDENTIFIER_FOUND",
                "normative_equivalence_verified": False,
                "expert_review": "NOT_RECORDED",
            }
        )
    missing = [row["control_id"] for row in mappings if not row["public_identifier_references"]]
    return {
        "protocol": VERSION,
        "author": "Codex",
        "checked_at": checked_at or datetime.now(timezone(timedelta(hours=7))).isoformat(),
        "review_scope": (
            "Factual reference IDs and edition metadata, not normative criterion validation"
        ),
        "sources": {
            "iso_open_data": {
                "dataset": "iso_deliverables_metadata",
                "publisher": "ISO",
                "url": ISO_DATASET_URL,
                "download_url": ISO_DOWNLOAD_URL,
                "sha256": iso_sha,
                "license": "ODC Attribution License (ODC-By) v1.0",
                "license_url": "https://opendatacommons.org/licenses/by/1-0/",
                "attribution": (
                    "Nguồn: ISO Open Data, iso_deliverables_metadata; giấy phép ODC-By v1.0."
                ),
                "usage_scope": (
                    "Selected metadata only; no license to reproduce full ISO standards "
                    "is asserted."
                ),
            },
            "nist_informative_references": {
                "publisher": "NIST",
                "url": NIST_SOURCE_URL,
                "download_url": NIST_DOWNLOAD_URL,
                "sha256": nist_sha,
                "terms_url": "https://www.nist.gov/copyrights-disclaimers",
                "attribution": "Nguồn mã tham chiếu: NIST CSF 2.0 Reference Tool export.",
                "usage_scope": (
                    "Factual identifiers and row numbers only; no third-party descriptive "
                    "text copied."
                ),
                "mapping_correctness_endorsed_by_nist": False,
                **export,
            },
        },
        "catalog_sha256_lf": {name: value["sha256_lf"] for name, value in source_files.items()},
        "standard_metadata": metadata,
        "mappings": mappings,
        "coverage": {
            "catalog_controls": len(control_ids),
            "catalog_criteria": len(criterion_ids),
            "scenario_families": len(scenario_ids),
            "controls_with_public_ids": 26 - len(missing),
            "missing_public_identifiers": missing,
            "reference_rows": sum(len(row["public_identifier_references"]) for row in mappings),
        },
        "identifier_audit_passed": not missing,
        "ac03_result": "PARTIAL_PUBLIC_REFERENCE_AUDIT",
        "full_standard_usage_rights_recorded": False,
        "expert_mapping_review_recorded": False,
        "ac03_full_acceptance_met": False,
        "limitations": [
            (
                "Public identifier cross-references do not validate the project's rubric "
                "or full control semantics."
            ),
            (
                "A NIST-hosted informative reference does not imply NIST correctness testing "
                "or endorsement."
            ),
            "ISO metadata rights do not grant rights to copy normative ISO content.",
            (
                "The frozen project edition is retained; historical or replacement records "
                "require explicit review."
            ),
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso-jsonl", type=Path, required=True)
    parser.add_argument("--nist-xlsx", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-iso-sha256")
    parser.add_argument("--expected-nist-sha256")
    parser.add_argument("--checked-at")
    args = parser.parse_args()
    result = audit(
        args.iso_jsonl,
        args.nist_xlsx,
        expected_iso_sha256=args.expected_iso_sha256,
        expected_nist_sha256=args.expected_nist_sha256,
        checked_at=args.checked_at,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(
        json.dumps(
            {
                "output": str(args.output),
                "coverage": result["coverage"],
                "ac03_full_acceptance_met": result["ac03_full_acceptance_met"],
            },
            ensure_ascii=False,
        )
    )
    return 0 if result["identifier_audit_passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
