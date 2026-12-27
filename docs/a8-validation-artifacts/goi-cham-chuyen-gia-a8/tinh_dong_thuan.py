"""Calculate paired reviewer agreement, Cohen's kappa and macro-F1 from CSV."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

LABELS = ("Compliant", "Non-Compliant", "Insufficient Evidence")


def load(path: Path) -> dict[str, str]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        required = {"criterion_id", "conclusion"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"{path}: thiếu cột criterion_id/conclusion")
        rows: dict[str, str] = {}
        for row in reader:
            key, label = (row.get("criterion_id") or "").strip(), (row.get("conclusion") or "").strip()
            if not key or key in rows or label not in LABELS:
                raise ValueError(f"{path}: mã trống/trùng hoặc nhãn không hợp lệ ở dòng {reader.line_num}")
            rows[key] = label
    return rows


def calculate(first: dict[str, str], second: dict[str, str]) -> dict[str, object]:
    if not first or set(first) != set(second):
        raise ValueError("Hai phiếu phải có cùng tập mã tiêu chí không rỗng")
    keys = sorted(first)
    n = len(keys)
    matrix = {a: {b: 0 for b in LABELS} for a in LABELS}
    for key in keys:
        matrix[first[key]][second[key]] += 1
    same = sum(matrix[label][label] for label in LABELS)
    observed = same / n
    expected = sum(sum(matrix[label].values()) * sum(matrix[row][label] for row in LABELS) for label in LABELS) / (n * n)
    kappa = (observed - expected) / (1 - expected) if expected < 1 else None
    f1_values = []
    for label in LABELS:
        tp = matrix[label][label]
        fp = sum(matrix[row][label] for row in LABELS if row != label)
        fn = sum(matrix[label][column] for column in LABELS if column != label)
        denominator = 2 * tp + fp + fn
        f1_values.append((2 * tp / denominator) if denominator else 0.0)
    return {"n_pairs": n, "labels": list(LABELS), "agreement_rate": observed, "cohen_kappa": kappa, "macro_f1_rater_2_vs_rater_1": sum(f1_values) / len(f1_values), "confusion_matrix_rows_rater_1_columns_rater_2": matrix, "note": "Nhãn của người chấm 1 là tham chiếu cho Macro-F1; đây không phải độ đúng so với đáp án chuẩn."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reviewer_1", type=Path)
    parser.add_argument("reviewer_2", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = calculate(load(args.reviewer_1), load(args.reviewer_2))
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
