"""ABC synthetic acceptance sources; frozen design labels stay outside upload folders."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

from scripts import a813_source_lab, physical_entry_fixtures
from scripts.development_export_fixtures import generate as development
from scripts.people_business_fixtures import generate as people_business
from scripts.people_source_fixtures import create as people
from scripts.physical_source_fixtures import create as physical
from scripts.technical_source_fixtures import create as technical

DEPARTMENTS = (
    "Ban giám đốc",
    "Nhân sự",
    "Kế toán",
    "Kinh doanh",
    "IT",
    "An toàn thông tin",
    "Phát triển phần mềm",
    "Vận hành và hỗ trợ",
)
CASES = {
    "A.6.1": "bad",
    "A.6.2": "missing",
    "A.6.3": "missing",
    "A.6.5": "bad",
    "A.6.6": "bad",
    "A.7.2": "before",
    "A.7.4": "missing",
    "A.8.8": "missing",
    "A.8.9": "bad",
    "A.8.13": "before",
    "A.8.15": "missing",
    "A.8.19": "bad",
    "A.8.25": "bad",
    "A.8.28": "bad",
    "A.8.32": "missing",
}


def csv_write(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def training(folder: Path, aid: str, case: str = "missing") -> None:
    folder.mkdir(parents=True, exist_ok=False)
    roster = [
        {
            "employee_id": f"EMP-{i:03d}",
            "system_id": "ABC",
            "period": "2026-Q4",
            "department": DEPARTMENTS[(i - 1) % 8],
        }
        for i in range(1, 151)
    ]
    courses = [
        {
            **r,
            "status": "completed",
            "score": 90,
            "completed_at": "2026-12-01T00:00:00+07:00",
            "expires_at": "2027-01-01T00:00:00+07:00",
        }
        for r in roster
    ]
    if case == "missing":
        courses = courses[:-1]
    elif case == "duplicate":
        courses.append(dict(courses[0]))
    elif case == "conflicting":
        courses.append(dict(courses[0], status="not_completed"))
    elif case == "expired":
        courses[0]["expires_at"] = "2026-12-02T00:00:00+07:00"
    elif case == "wrong_person":
        courses[0]["employee_id"] = "OTHER-PERSON"
    elif case == "wrong_period":
        courses[0]["period"] = "2025-Q4"
    elif case == "violation":
        courses[0]["score"] = 20
    elif case != "complete":
        raise ValueError("Unknown synthetic training case")
    csv_write(folder / "roster.csv", roster)
    csv_write(folder / "courses.csv", courses)
    policy = dict(
        evidence_schema="training-policy-v1",
        assessment_id=aid,
        system_id="ABC",
        period="2026-Q4",
        version="ABC-150-1",
        minimum_score=80,
        is_synthetic=True,
        effective_at="2026-01-01T00:00:00+07:00",
        expires_at="2027-01-01T00:00:00+07:00",
        measured_at="2026-12-12T00:00:00+07:00",
    )
    (folder / "policy.json").write_text(json.dumps(policy), encoding="utf-8")


def normalize_people(folder: Path) -> None:
    """Link the HR sample to the master roster without inventing extra employees."""
    roster_path = folder / "roster.csv"
    with roster_path.open(encoding="utf-8", newline="") as stream:
        original = list(csv.DictReader(stream))
    mapping = {row["employee_id"]: f"EMP-{i:03d}" for i, row in enumerate(original, 1)}
    policy_path = folder / "policy.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    for path in folder.glob("*.csv"):
        with path.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        for row in rows:
            for key, value in row.items():
                if value in mapping:
                    row[key] = mapping[value]
        csv_write(path, rows)
        role = path.stem
        if role in policy["sources"]:
            policy["sources"][role] = hashlib.sha256(path.read_bytes()).hexdigest()
    policy_path.write_text(json.dumps(policy, ensure_ascii=False, indent=2), encoding="utf-8")


def repair(cid: str, aid: str, root: Path) -> Path:
    """Add synthetic submissions or an isolated restore; never rewrite the before files."""
    if cid == "A.7.2":
        physical_entry_fixtures.create(root / cid, aid, "after")
        return root / cid / "after"
    if cid == "A.8.13":
        a813_source_lab.repair(root / cid)
        return root / cid / "after"
    after = root / (cid + "-after")
    if cid == "A.6.3":
        after.mkdir(exist_ok=False)
        with (root / cid / "roster.csv").open(encoding="utf-8", newline="") as stream:
            last = list(csv.DictReader(stream))[-1]
        csv_write(
            after / "independent-completion-receipt.csv",
            [
                dict(
                    **last,
                    status="completed",
                    score=90,
                    completed_at="2026-12-11T00:00:00+07:00",
                    expires_at="2027-01-01T00:00:00+07:00",
                )
            ],
        )
    elif cid == "A.6.5":
        people_business(cid, aid, after, "complete")
        normalize_people(after)
        policy = json.loads((after / "policy.json").read_text(encoding="utf-8"))
        policy["version"] = "HR-2"
        policy["supersedes_version"] = "HR-1"
        (after / "policy.json").write_text(json.dumps(policy), encoding="utf-8")
    elif cid in ("A.8.28", "A.8.32"):
        development(cid, aid, after, "complete")
        policy = json.loads((after / "policy.json").read_text(encoding="utf-8"))
        policy["version"] = "TECH-2"
        policy["supersedes_version"] = "TECH-1"
        (after / "policy.json").write_text(json.dumps(policy), encoding="utf-8")
    else:
        raise ValueError("No fixed ABC repair fixture for this control")
    return after


def prepare(aid: str, output: Path) -> dict:
    if output.exists():
        raise ValueError("Preserve previous ABC sources; choose a fresh output directory")
    output.mkdir(parents=True)
    expected = []
    for group, count in ((6, 8), (7, 14), (8, 34)):
        for number in range(1, count + 1):
            cid = f"A.{group}.{number}"
            case = CASES.get(cid, "complete")
            folder = output / cid
            if cid == "A.6.3":
                training(folder, aid, case)
            elif cid == "A.7.2":
                physical_entry_fixtures.create(folder, aid, "before")
                folder = folder / "before"
            elif cid == "A.8.13":
                a813_source_lab.begin(folder, aid)
                folder = folder / "before"
            elif group == 6:
                if cid in ("A.6.1", "A.6.5"):
                    people_business(cid, aid, folder, case)
                else:
                    people(cid, aid, folder, case)
                normalize_people(folder)
            elif group == 7:
                physical(cid, aid, folder, case)
            elif cid in ("A.8.25", "A.8.28", "A.8.32"):
                development(cid, aid, folder, case)
            else:
                technical(cid, aid, folder, case)
            label = (
                "Compliant"
                if case == "complete"
                else "Insufficient Evidence"
                if case == "missing" or cid == "A.6.5"
                else "Partially Compliant"
            )
            expected.append(
                dict(
                    control_id=cid,
                    case=case,
                    expected=label,
                    folder=str(folder.resolve()),
                    sample_scope=(
                        "150 synthetic staff"
                        if cid == "A.6.3"
                        else "same-backup isolated Docker bytes"
                        if cid == "A.8.13"
                        else "three scoped synthetic records or declared inspection sample"
                    ),
                )
            )
    manifest = {
        str(p.relative_to(output)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in output.rglob("*")
        if p.is_file()
    }
    result = dict(
        protocol="abc-150-frozen-design-v1",
        synthetic=True,
        assessment_id=aid,
        expert_labels=0,
        company_size=150,
        departments=list(DEPARTMENTS),
        sites=["SITE-A", "SITE-B"],
        cases=expected,
        file_sha256=manifest,
    )
    # Oracle file is a sibling, never uploaded with a control's sources.
    oracle = output.with_name(output.name + "-locked-design.json")
    oracle.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    oracle.with_suffix(".sha256").write_text(
        hashlib.sha256(oracle.read_bytes()).hexdigest(), encoding="ascii"
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assessment", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--repair", choices=("A.6.3", "A.6.5", "A.7.2", "A.8.13", "A.8.28", "A.8.32")
    )
    args = parser.parse_args()
    if args.repair:
        print(repair(args.repair, args.assessment, args.output))
    else:
        print(json.dumps(prepare(args.assessment, args.output), ensure_ascii=False))
