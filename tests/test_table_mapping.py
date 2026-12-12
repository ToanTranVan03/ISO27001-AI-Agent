import json
from io import BytesIO

import pytest
from openpyxl import Workbook

from evidence_collectors.located_reader import read_locations
from evidence_collectors.table_mapping import discover, read_rows, validate


def wrapped(name, raw):
    from hashlib import sha256

    return {
        "file": name,
        "original_sha256": sha256(raw).hexdigest(),
        "source_locations": read_locations(name, raw),
    }


def test_multiple_sheets_preamble_aliases_and_source_cells_are_retained():
    book = Workbook()
    for sheet in (book.active, book.create_sheet("Second")):
        sheet.append(["BÁO CÁO NHÂN SỰ THÁNG 12"])
        sheet.append([])
        sheet.append(["MNV", "Hệ thống", "Kỳ đánh giá"])
        sheet.append(["HR-9X", "ORG-Z", "2026-12"])
    stream = BytesIO()
    book.save(stream)
    wrapper = wrapped("roster.xlsx", stream.getvalue())
    rows = read_rows(wrapper)
    assert len(rows) == 2
    assert rows[0][0] == {"employee_id": "HR-9X", "system_id": "ORG-Z", "period": "2026-12"}
    assert rows[0][1]["employee_id"]["cell"] == "A4"
    assert all(t["header_row"] == 3 and t["preamble_rows"] == [1] for t in discover(wrapper))


def test_csv_blank_preamble_and_repeated_header_are_visible_not_records():
    raw = (
        b"SYNTHETIC REPORT\n\nStaff ID,System,Assessment Period\nHR9,LAB,2026-12\n\n"
        b"Staff ID,System,Assessment Period\nHR10,LAB,2026-12\n"
    )
    wrapper = wrapped("roster.csv", raw)
    assert [r[0]["employee_id"] for r in read_rows(wrapper)] == ["HR9", "HR10"]
    preview = discover(wrapper)[0]
    assert preview["header_row"] == 3 and preview["blank_rows"] == [2, 5]
    assert preview["repeated_header_rows"] == [6] and preview["record_rows"] == 2


def test_ambiguous_code_is_not_guessed_and_confirmation_is_source_bound():
    wrapper = wrapped("roster.csv", b"code,system_id,period\nHR9,LAB,2026-12\n")
    assert "employee_id" not in read_rows(wrapper)[0][0]
    spec = {
        "original_sha256": wrapper["original_sha256"],
        "tables": [{"scope": "csv", "header_row": 1, "columns": {"1": "employee_id"}}],
    }
    validate(spec, wrapper)
    wrapper["field_mappings"] = {**spec, "confirmed_by": "synthetic-reader"}
    assert read_rows(wrapper)[0][0]["employee_id"] == "HR9"
    assert read_rows(wrapper)[0][1]["employee_id"]["column"] == 1
    wrapper["field_mappings"]["original_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="SHA"):
        read_rows(wrapper)


@pytest.mark.parametrize(
    "columns", [{"1": "score", "2": "score"}, {"7": "score"}, {"1": "invented"}]
)
def test_duplicate_absent_or_unknown_mapping_fields_are_rejected(columns):
    wrapper = wrapped("source.csv", b"employee_id,system_id,period\nHR9,LAB,2026-12\n")
    with pytest.raises(ValueError):
        validate(
            {
                "original_sha256": wrapper["original_sha256"],
                "tables": [{"scope": "csv", "header_row": 1, "columns": columns}],
            },
            wrapper,
        )


def test_source_intake_requires_confirmation_before_using_an_override():
    from evidence_collectors.source_intake import controls, prepare

    raw = b"code,system_id,period\nHR9,LAB,2026-12\n"
    wrapper = wrapped("roster.csv", raw)
    spec = {
        "original_sha256": wrapper["original_sha256"],
        "tables": [{"scope": "csv", "header_row": 1, "columns": {"1": "employee_id"}}],
    }
    c = controls()[0]
    args = [
        "7f7c009b-bdcd-5b33-934e-15251ad2c976",
        c["control_id"],
        "roster.csv",
        raw,
        c["expected_evidence_types"][0],
        "Synthetic header review",
    ]
    with pytest.raises(ValueError, match="xác nhận"):
        prepare(*args, field_mapping=spec)
    item = prepare(*args, field_mapping=spec, mapping_confirmation="lab-reader")
    content = json.loads(item["extracted_text"])
    assert content["field_mappings"]["confirmed_by"] == "lab-reader"
    assert content["provenance_verified"] is False
