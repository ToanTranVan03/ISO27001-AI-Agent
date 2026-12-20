"""Synthetic input integrity; not professional labels or model-quality measurements."""

import csv
import hashlib
import json

import pytest

from scripts.abc_acceptance_fixtures import normalize_people, training
from scripts.people_source_fixtures import create


@pytest.mark.parametrize(
    "case,count",
    [
        ("complete", 150),
        ("missing", 149),
        ("duplicate", 151),
        ("conflicting", 151),
        ("expired", 150),
        ("wrong_person", 150),
        ("wrong_period", 150),
        ("violation", 150),
    ],
)
def test_training_sources_are_scoped_and_reproducible(tmp_path, case, count):
    root = tmp_path / "synthetic"
    training(root, "synthetic-assessment", case)
    with (root / "roster.csv").open(encoding="utf-8", newline="") as stream:
        roster = list(csv.DictReader(stream))
    with (root / "courses.csv").open(encoding="utf-8", newline="") as stream:
        courses = list(csv.DictReader(stream))
    assert len(roster) == 150 and len({r["employee_id"] for r in roster}) == 150
    assert len(courses) == count
    assert len({r["department"] for r in roster}) == 8
    assert all(r["system_id"] == "ABC" for r in roster)
    policy = json.loads((root / "policy.json").read_text(encoding="utf-8"))
    assert policy["assessment_id"] == "synthetic-assessment" and policy["is_synthetic"] is True
    with pytest.raises(FileExistsError):
        training(root, "another-assessment", case)


def test_hr_sample_links_to_master_and_retains_valid_hashes(tmp_path):
    root = tmp_path / "hr"
    create("A.6.2", "synthetic-assessment", root)
    normalize_people(root)
    policy = json.loads((root / "policy.json").read_text(encoding="utf-8"))
    with (root / "roster.csv").open(encoding="utf-8", newline="") as stream:
        assert {r["employee_id"] for r in csv.DictReader(stream)} == {
            "EMP-001",
            "EMP-002",
            "EMP-003",
        }
    with (root / "contracts.csv").open(encoding="utf-8", newline="") as stream:
        assert all(r["signer_id"] == r["employee_id"] for r in csv.DictReader(stream))
    for role, file in [
        ("roster", "roster.csv"),
        ("contracts", "contracts.csv"),
        ("template", "template.docx"),
    ]:
        assert policy["sources"][role] == hashlib.sha256((root / file).read_bytes()).hexdigest()
