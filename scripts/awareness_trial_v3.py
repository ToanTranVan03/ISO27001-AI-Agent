"""New synthetic ABC awareness cases, preserving the historical ABC fixture."""

import argparse
import csv
import json
from hashlib import sha256
from pathlib import Path

from scripts.training_awareness_fixtures import create as original

CASES = {
    "complete": "Compliant",
    "attendance_only": "Insufficient Evidence",
    "unfinished": "Partially Compliant",
    "below_threshold": "Partially Compliant",
    "wrong_person": "Insufficient Evidence",
    "expired": "Insufficient Evidence",
    "conflict": "Insufficient Evidence",
    "missing_department": "Insufficient Evidence",
    "before_supplement": "Insufficient Evidence",
    "after_supplement": "Compliant",
}


def read(path):
    with path.open(encoding="utf8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_rows(path, rows):
    with path.open("w", encoding="utf8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def create(cid, assessment, output, case="complete", seed=20261223):
    if case not in CASES:
        raise ValueError("Unknown awareness trial")
    original(cid, assessment, output, "complete", seed)
    folder = Path(output)
    from openpyxl import load_workbook

    roster_path = folder / "unrelated-name.xlsx"
    workbook = load_workbook(roster_path)
    sheet = workbook.active
    sheet.cell(1, 4, "department")
    for index in range(50):
        sheet.cell(index + 2, 4, f"DEPT-{index // 10 + 1}")
    workbook.save(roster_path)
    policy_path = folder / "policy.json"
    policy = json.loads(policy_path.read_text(encoding="utf8"))
    policy.update(
        version="ABC-AWARENESS-3",
        awareness_minimum_score=80,
        threshold_basis=(
            "Synthetic tenant research policy, CODEX_BUILD_SPEC 5.5; not an ISO threshold"
        ),
    )
    policy_path.write_text(json.dumps(policy, ensure_ascii=False), encoding="utf8")
    path = folder / "quiz-responses.csv"
    rows = read(path)
    for row in rows:
        row["awareness_score"] = "90"
    if case == "below_threshold":
        for row in rows[:3]:
            row["awareness_score"] = "60"
    if case == "wrong_person":
        rows[0]["employee_id"] = "OUTSIDE-SCOPE"
    if case in ("missing_department", "before_supplement"):
        # Deterministic group of ten roster members; not a claim about real HR.
        excluded = {row["employee_id"] for row in rows[:30]}
        rows = [row for row in rows if row["employee_id"] not in excluded]
    if case == "conflict":
        rows.append(dict(rows[0], awareness_score="50"))
    write_rows(path, rows)
    registry_path = folder / "quiz-register.json"
    registry = json.loads(registry_path.read_text(encoding="utf8"))
    registry["sources"]["responses"] = sha256(path.read_bytes()).hexdigest()
    if case == "expired":
        registry["expires_at"] = policy["measured_at"]
    registry_path.write_text(json.dumps(registry), encoding="utf8")
    if case == "unfinished":
        training_path = folder / "details.csv"
        training = read(training_path)
        training[0]["status"] = "not_completed"
        write_rows(training_path, training)
    if case == "attendance_only":
        path.unlink()
    return policy


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", default="A.6.3")
    parser.add_argument("--assessment", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--case", choices=CASES, default="complete")
    parser.add_argument("--seed", type=int, default=20261223)
    args = parser.parse_args()
    create(args.control, args.assessment, args.output, args.case, args.seed)
