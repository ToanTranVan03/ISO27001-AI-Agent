import csv
import importlib.util
import json
from pathlib import Path
from zipfile import ZipFile

import pytest

from scripts.create_external_a8_packet import build

CALCULATOR_PATH = (
    Path(__file__).resolve().parents[1]
    / "docs/a8-validation-artifacts/goi-cham-chuyen-gia-a8/tinh_dong_thuan.py"
)
SPEC = importlib.util.spec_from_file_location("external_a8_agreement", CALCULATOR_PATH)
CALCULATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CALCULATOR)
calculate = CALCULATOR.calculate


def test_packet_is_six_criterion_blind_and_contains_no_answer_key(tmp_path):
    folder = tmp_path / "packet"
    archive_path = build(folder)
    with ZipFile(archive_path) as archive:
        names = set(archive.namelist())
        assert len(names) == 17
        assert "tinh_dong_thuan.py" in names
        assert not any("oracle" in name.lower() or "answer" in name.lower() for name in names)
        manifest = json.loads(archive.read("manifest.json"))
        rubric = json.loads(archive.read("rubric.json"))
        assert len(manifest["criteria"]) == 6
        assert len(rubric["criteria"]) == 6
        assert "expected_labels" not in manifest
        rows = list(csv.DictReader(archive.read("phieu-cham.csv").decode("utf-8-sig").splitlines()))
        assert len(rows) == 6
        assert all(not row["conclusion"] for row in rows)
        assert set(rubric["labels"]) == {"Compliant", "Non-Compliant", "Insufficient Evidence"}


def test_agreement_calculates_paired_rate_kappa_and_macro_f1():
    result = calculate(
        {"C1": "Compliant", "C2": "Non-Compliant", "C3": "Insufficient Evidence"},
        {"C1": "Compliant", "C2": "Insufficient Evidence", "C3": "Insufficient Evidence"},
    )
    assert result["n_pairs"] == 3
    assert result["agreement_rate"] == pytest.approx(2 / 3)
    assert result["cohen_kappa"] == pytest.approx(0.5)
    assert 0 <= result["macro_f1_rater_2_vs_rater_1"] <= 1
    assert "không phải độ đúng" in result["note"]


def test_agreement_rejects_mismatched_or_duplicate_cases():
    with pytest.raises(ValueError, match="cùng tập mã"):
        calculate({"C1": "Compliant"}, {"C2": "Compliant"})
    with pytest.raises(ValueError, match="cùng tập mã"):
        calculate({}, {})
