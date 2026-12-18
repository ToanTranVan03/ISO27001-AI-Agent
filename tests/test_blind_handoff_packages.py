"""End-to-end blind-review package export & intake verification (`test_data=True` in `tmp_path`).

Never writes to any real expert ledger (`AC06` stays 0/27, `AC13` stays 0/2).
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from openpyxl import load_workbook

import prepare_a88_criterion_handoff as a88
import receive_ac06
from backend.employee_workflow import training_feedback
from scripts.export_blind_review_packages import (
    FORBIDDEN_LEAK_MARKERS,
    export_ac06_package,
    export_ac13_a88_package,
)
from scripts.review_workbook import export_csv as workbook_to_csv


def test_ac06_blind_package_export_and_test_intake(tmp_path: Path) -> None:
    pkg_dir = tmp_path / "AC06_27_y"
    meta = export_ac06_package(pkg_dir)
    zip_path = pkg_dir / meta["zip_file"]
    assert zip_path.is_file()
    assert (pkg_dir / "phieu-ac06.csv").is_file()
    assert (pkg_dir / "phieu-ac06.xlsx").is_file()
    assert (pkg_dir / "HUONG_DAN_CHAM_AC06.md").is_file()

    # Zero leakage check across neutral files.
    for name in ("cases.json", "rubric.json", "phieu-ac06.csv", "manifest.json"):
        raw = (pkg_dir / name).read_text(encoding="utf-8-sig").casefold()
        for forbidden in FORBIDDEN_LEAK_MARKERS:
            assert forbidden not in raw

    # Fill the Excel template with trial data (`test_data=True`), convert to CSV, and ingest.
    cases = {
        c["case_id"]: c
        for c in json.loads((pkg_dir / "cases.json").read_text(encoding="utf-8"))
    }
    wb_copy = tmp_path / "filled-ac06.xlsx"
    wb_copy.write_bytes((pkg_dir / "phieu-ac06.xlsx").read_bytes())
    wb = load_workbook(wb_copy)
    ws = wb["Phieu"]
    for row_idx in range(2, ws.max_row + 1):
        case_id = str(ws.cell(row_idx, 2).value)
        answer = cases[case_id]["answer"]
        ws.cell(row_idx, 4).value = "Chuyên gia — dữ liệu thử"
        ws.cell(row_idx, 5).value = "present"
        ws.cell(row_idx, 6).value = f"{case_id}.answer: {answer}"
        ws.cell(row_idx, 7).value = "Dữ liệu thử kiểm tra nạp phiếu tự động."
        ws.cell(row_idx, 8).value = "2026-12-18T08:00:00+07:00"
        ws.cell(row_idx, 9).value = "2026-12-18T08:05:00+07:00"
        ws.cell(row_idx, 10).value = "no"
    wb.save(wb_copy)

    returned_csv = tmp_path / "returned-ac06.csv"
    workbook_to_csv(zip_path, meta["zip_sha256"], wb_copy, returned_csv)

    store = tmp_path / "ac06-trial-store"
    res = receive_ac06.receive(
        zip_path, returned_csv, store, meta["zip_sha256"], test_data=True
    )
    assert res["structurally_valid"] == 27
    assert res["inserted"] == 27
    assert res["expert_labels"] == 0
    assert not res["issues"] and not res["missing_pairs"]

    # Build a synthetic system snapshot to verify agreement computation end-to-end.
    snapshot = {
        receive_ac06.digest(c["answer"].encode()): {
            "question_sha256": receive_ac06.digest(c["question"].encode()),
            "checks": training_feedback(c["answer"])["checks"],
            "model_assessment": {
                "status": "HUMAN_REVIEW",
                "citations_valid": False,
                "raw": {"evidence": []},
            },
        }
        for c in cases.values()
    }
    sys_file = tmp_path / "system-snapshot.json"
    sys_file.write_text(json.dumps(snapshot, ensure_ascii=False), encoding="utf-8")
    comp = receive_ac06.comparison(
        zip_path,
        sys_file,
        store / "labels.json",
        tmp_path / "ac06-comparison.json",
        meta["zip_sha256"],
        test_data=True,
    )
    assert comp["valid_test_labels"] == 27
    assert comp["valid_expert_labels"] == 0
    assert comp["expert_agreement"] is None
    assert comp["comparable"] == 27
    assert (tmp_path / "ac06-comparison.html").is_file()


def test_ac13_a88_blind_package_export_and_test_intake(tmp_path: Path) -> None:
    pkg_dir = tmp_path / "AC13_A88_2_tieu_chi"
    meta = export_ac13_a88_package(pkg_dir)
    zip_path = pkg_dir / meta["zip_file"]
    assert zip_path.is_file()
    assert (pkg_dir / "phieu-cham.csv").is_file()
    assert (pkg_dir / "phieu-cham.xlsx").is_file()
    assert (pkg_dir / "HUONG_DAN_CHAM_AC13_A88.md").is_file()
    assert len(meta["sources"]) == 3

    # Verify zero leakage of AI conclusions in every source/manifest/form file.
    for path in pkg_dir.iterdir():
        if path.suffix.lower() in (".json", ".csv", ".md") and not path.name.startswith(
            "HUONG_DAN_"
        ):
            raw = path.read_text(encoding="utf-8-sig").casefold()
            for forbidden in FORBIDDEN_LEAK_MARKERS:
                assert forbidden not in raw

    report_path = Path("docs/a8-results/a88-criterion-edge-1201.json")
    run, manifest, sources = a88.open_packet(
        zip_path, report_path, rubric_sha256=meta["rubric_sha256"]
    )
    assert len(sources) == 3

    # Fill CSV with trial labels (`test_data=True`) and verify 1-command intake + agreement.
    with (pkg_dir / "phieu-cham.csv").open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 2

    web_file = next(name for name in sources if name.startswith("WEB-"))
    live_file = next(name for name in sources if name.startswith("LIVE-A88-"))
    for row in rows:
        is_scan = row["criterion"] == "periodic_vulnerability_scan"
        row.update(
            reviewer="Chuyên gia — dữ liệu thử",
            conclusion="Insufficient Evidence",
            citations=f"{web_file}:$.periodicity_confirmed" if is_scan else f"{live_file}:$.output",
            rationale="Dữ liệu thử xác minh quy trình đối chiếu A.8.8, không phải nhãn thật.",
            started_at="2026-12-18T09:00:00+07:00",
            submitted_at="2026-12-18T09:04:00+07:00",
            seen_agent_result="no",
        )
    returned_csv = tmp_path / "returned-a88.csv"
    with returned_csv.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(a88.FIELDS))
        writer.writeheader()
        writer.writerows(rows)

    checked = a88.checked_return(run, manifest, sources, returned_csv, test_data=True)
    assert not checked["issues"]
    assert checked["structurally_valid"] == 2
    assert checked["test_labels"] == 2
    assert checked["expert_labels"] == 0
    assert checked["expert_match_rate"] is None
    assert checked["comparison"]["matched"] == 2
    assert checked["comparison"]["match_rate"] == 1.0

    out_json = tmp_path / "a88-comparison.json"
    a88.write_comparison_output(
        out_json,
        zip_path,
        report_path,
        manifest,
        sources,
        {"packet_sha256": manifest["packet_sha256"], **checked},
    )
    assert out_json.is_file() and out_json.with_suffix(".html").is_file()
