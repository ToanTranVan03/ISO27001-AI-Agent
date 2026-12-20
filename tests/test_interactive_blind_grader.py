"""Unit tests for `scripts/interactive_blind_grader.py` on `tmp_path` only.

Never writes to any real expert ledger (`AC06` stays 0/27, `AC13` stays 0/2).
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timedelta
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

import prepare_a88_criterion_handoff as a88
import receive_ac06
from prepare_ac06_handoff import export_packet
from scripts import interactive_blind_grader as grader


def test_ac06_interactive_grader_outputs_valid_csv_and_resumes_draft(tmp_path: Path) -> None:
    packet = tmp_path / "ac06-packet.zip"
    sha = export_packet(Path("frontend-react/tests/ac06-answers.json"), packet)
    out_csv = tmp_path / "phieu-ac06.csv"

    base_time = datetime(2026, 12, 18, 9, 0, 0, tzinfo=grader.VN_TZ)
    ticks = iter(base_time + timedelta(seconds=10 * i) for i in range(100))

    # Build answers: reviewer, seen=no, then for 9 cases x 3 criteria: label, quote(*), rationale.
    # Include one invalid quote on C01 to verify rejection and retry.
    inputs = ["Chuyên gia — dữ liệu thử", "no"]
    for idx in range(27):
        inputs.append("1")  # present
        if idx == 0:
            inputs.append("đoạn trích bịa không có trong câu trả lời")
        inputs.append("*")  # verbatim full answer
        inputs.append("Lý do kiểm thử định dạng phiếu tự động.")
    it = iter(inputs)

    grader.grade_ac06(
        packet,
        out_csv,
        input_fn=lambda _p: next(it),
        print_fn=lambda _m: None,
        clock_fn=lambda: next(ticks),
    )

    assert out_csv.is_file()
    assert not grader._draft_path(out_csv).exists()

    # Validate directly with receive_ac06.validate(test_data=True).
    result = receive_ac06.validate(packet, out_csv, expected_sha=sha, test_data=True)
    assert result["structurally_valid"] == 27
    assert not result["issues"]
    assert not result["missing_pairs"]

    with out_csv.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 27
    assert all(r["started_at"].endswith("+07:00") for r in rows)
    assert all(r["submitted_at"].endswith("+07:00") for r in rows)
    assert all(r["citation"].startswith(f"{r['case_id']}.answer: ") for r in rows)


def test_a88_interactive_grader_validates_citations_and_outputs_valid_csv(tmp_path: Path) -> None:
    report = Path("docs/a8-results/a88-criterion-edge-1201.json")
    run, anchors = a88.read_run(report)
    manifest = a88.metadata(run, anchors)
    manifest["packet_sha256"] = a88.digest(manifest)

    scan_file, live_file_1, live_file_2 = sorted(manifest["sources"])
    sources = {
        scan_file: {"periodicity_confirmed": False, "real_vulnerability_feed": False},
        live_file_1: {"tool": "live_package_versions", "scope": "Container Debian lab"},
        live_file_2: {"tool": "live_os_configuration", "scope": "Container Debian lab"},
    }
    packet = tmp_path / "a88-packet.zip"
    with ZipFile(packet, "x", ZIP_DEFLATED) as zf:
        for name, data in sources.items():
            zf.writestr(name, json.dumps(data, ensure_ascii=False))
        zf.writestr(a88.RUBRIC, "# Rubric kiểm thử\n")
        zf.writestr(a88.FORM, a88.blank_form(manifest))
        zf.writestr(a88.MANIFEST, json.dumps(manifest, ensure_ascii=False))

    out_csv = tmp_path / "phieu-a88.csv"
    base_time = datetime(2026, 12, 18, 10, 0, 0, tzinfo=grader.VN_TZ)
    ticks = iter(base_time + timedelta(seconds=30 * i) for i in range(20))

    inputs = iter(
        [
            "Chuyên gia — dữ liệu thử",
            "no",
            "3",  # Insufficient Evidence for periodic_vulnerability_scan
            "wrong.json:$.missing",  # rejected
            "1",  # valid catalog index
            "Thiếu chính sách tần suất và lịch sử quét nhiều kỳ.",
            "3",  # Insufficient Evidence for os_patch_verification
            f"{live_file_1}:$.scope;{live_file_2}:$.scope",  # valid direct path
            "Nguồn chỉ ghi hiện trạng container, chưa có hồ sơ vá VM.",
        ]
    )

    grader.grade_a88(
        packet,
        out_csv,
        input_fn=lambda _p: next(inputs),
        print_fn=lambda _m: None,
        clock_fn=lambda: next(ticks),
    )

    assert out_csv.is_file()
    assert not grader._draft_path(out_csv).exists()

    accepted, issues = a88.validate_return(out_csv, manifest, sources)
    assert not issues
    assert set(accepted) == {"periodic_vulnerability_scan", "os_patch_verification"}
    assert all(row["started_at"].endswith("+07:00") for row in accepted.values())
    assert all(row["submitted_at"].endswith("+07:00") for row in accepted.values())


def test_draft_resume_skips_already_graded_a88_criterion(tmp_path: Path) -> None:
    report = Path("docs/a8-results/a88-criterion-edge-1201.json")
    run, anchors = a88.read_run(report)
    manifest = a88.metadata(run, anchors)
    manifest["packet_sha256"] = a88.digest(manifest)
    scan_file, live_file_1, live_file_2 = sorted(manifest["sources"])
    sources = {
        scan_file: {"periodicity_confirmed": False},
        live_file_1: {"scope": "Container"},
        live_file_2: {"scope": "Container"},
    }
    packet = tmp_path / "a88-resume.zip"
    with ZipFile(packet, "x", ZIP_DEFLATED) as zf:
        for name, data in sources.items():
            zf.writestr(name, json.dumps(data))
        zf.writestr(a88.RUBRIC, "# Rubric\n")
        zf.writestr(a88.FORM, a88.blank_form(manifest))
        zf.writestr(a88.MANIFEST, json.dumps(manifest))

    out_csv = tmp_path / "phieu-resume.csv"
    # First run aborts after first criterion via KeyboardInterrupt.
    first_inputs = iter(
        [
            "Chuyên gia — dữ liệu thử",
            "no",
            "3",
            f"{scan_file}:$.periodicity_confirmed",
            "Chưa có lịch sử quét định kỳ trong gói nguồn.",
        ]
    )

    def interrupt_on_second(prompt: str) -> str:
        try:
            return next(first_inputs)
        except StopIteration as exc:
            raise KeyboardInterrupt from exc

    base_time = datetime(2026, 12, 18, 11, 0, 0, tzinfo=grader.VN_TZ)
    ticks = iter(base_time + timedelta(seconds=15 * i) for i in range(20))
    with pytest.raises(KeyboardInterrupt):
        grader.grade_a88(
            packet,
            out_csv,
            input_fn=interrupt_on_second,
            print_fn=lambda _m: None,
            clock_fn=lambda: next(ticks),
        )
    assert grader._draft_path(out_csv).is_file()

    # Second run resumes and only prompts for the 2nd criterion.
    second_inputs = iter(
        [
            "3",
            f"{live_file_1}:$.scope",
            "Chưa có hồ sơ vá hệ điều hành trước và sau trên VM.",
        ]
    )
    grader.grade_a88(
        packet,
        out_csv,
        input_fn=lambda _p: next(second_inputs),
        print_fn=lambda _m: None,
        clock_fn=lambda: next(ticks),
    )
    accepted, issues = a88.validate_return(out_csv, manifest, sources)
    assert not issues and len(accepted) == 2
