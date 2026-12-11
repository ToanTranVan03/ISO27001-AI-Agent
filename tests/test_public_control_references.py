"""Check edition, snapshot integrity and the public-only scope of the AC03 identifier audit."""

import hashlib
import json
import shutil
from datetime import datetime

import pytest
from openpyxl import Workbook

from scripts.audit_public_control_references import ROOT, audit


@pytest.fixture
def snapshots(tmp_path):
    folder = tmp_path / "configs"
    folder.mkdir()
    for name in ("controls.yaml", "criteria.yaml", "scenarios.yaml"):
        shutil.copyfile(ROOT / "configs" / name, folder / name)
    rows = [
        {
            "id": 82875,
            "reference": "ISO/IEC 27001:2022",
            "edition": 3,
            "publicationDate": "2022-10-25",
            "currentStage": 6060,
            "replacedBy": None,
            "title": "RESTRICTED_TITLE_SENTINEL",
            "scope": "RESTRICTED_NORMATIVE_SENTINEL",
        },
        {
            "id": 75652,
            "reference": "ISO/IEC 27002:2022",
            "edition": 3,
            "publicationDate": "2022-02-15",
            "currentStage": 6060,
            "replacedBy": [94703],
        },
        {
            "id": 77802,
            "reference": "ISO/IEC 27007:2020",
            "edition": 3,
            "publicationDate": "2020-01-21",
            "currentStage": 9092,
            "replacedBy": [92416],
        },
        {
            "id": 92416,
            "reference": "ISO/IEC DIS 27007",
            "edition": 4,
            "publicationDate": None,
            "currentStage": 4060,
            "replacedBy": None,
        },
    ]
    iso = tmp_path / "iso.jsonl"
    iso.write_text("\n".join(json.dumps(row) for row in rows), encoding="utf8")
    workbook = Workbook()
    intro = workbook.active
    intro.title = "Introduction"
    intro.append(
        ["Read Me", "This export is a user generated version versus an official NIST publication."]
    )
    intro.append(["Generated Date", datetime(2026, 12, 11, 7, 59, 8)])
    sheet = workbook.create_sheet("CSF 2.0")
    sheet.append(
        ["Function", "Category", "Subcategory", "Implementation Examples", "Informative References"]
    )
    controls = json.loads((folder / "controls.yaml").read_bytes())
    for index, row in enumerate(controls):
        reference = row["id"].removeprefix("A.")
        # Both explicit source encodings are supported; description text must not leak.
        prefix = "Annex A Controls: " if index % 2 else "Control  "
        sheet.append(
            [
                None,
                None,
                f"GV.OC-01: RESTRICTED_THIRD_PARTY_SENTINEL_{index}",
                "PRIVATE_EXAMPLE_SENTINEL",
                f"ISO/IEC 27001:2022: {prefix}{reference}",
            ]
        )
    nist = tmp_path / "nist.xlsx"
    workbook.save(nist)
    workbook.close()
    return iso, nist, folder


def run_audit(snapshots):
    iso, nist, folder = snapshots
    return audit(iso, nist, catalog_root=folder, checked_at="2026-12-11T20:00:00+07:00")


def test_all_public_ids_are_bound_to_project_criteria_and_scenarios_without_text(snapshots):
    report = run_audit(snapshots)
    assert report["identifier_audit_passed"]
    assert report["coverage"] == {
        "catalog_controls": 26,
        "catalog_criteria": 26,
        "scenario_families": 20,
        "controls_with_public_ids": 26,
        "missing_public_identifiers": [],
        "reference_rows": 26,
    }
    for row in report["mappings"]:
        assert row["criterion_ids"] and row["scenario_ids"]
        assert row["expert_review"] == "NOT_RECORDED"
        assert row["normative_equivalence_verified"] is False
        assert row["public_identifier_references"][0]["row"] >= 2
        assert all(source["source_type"] == "research_rubric" for source in row["rubric_sources"])
    text = json.dumps(report)
    assert "SENTINEL" not in text
    assert str(snapshots[0].parent) not in text
    assert report["ac03_full_acceptance_met"] is False
    assert report["full_standard_usage_rights_recorded"] is False
    assert report["expert_mapping_review_recorded"] is False


def test_wrong_metadata_edition_is_rejected_instead_of_silently_upgraded(snapshots):
    iso, _, _ = snapshots
    iso.write_text(
        iso.read_text(encoding="utf8").replace("27001:2022", "27001:2013"), encoding="utf8"
    )
    with pytest.raises(ValueError, match="27001:2022"):
        run_audit(snapshots)


def test_wrong_workbook_edition_never_supplies_a_2022_identifier(snapshots):
    from openpyxl import load_workbook

    _, path, _ = snapshots
    workbook = load_workbook(path)
    sheet = workbook["CSF 2.0"]
    for row in sheet.iter_rows(min_row=2):
        row[4].value = row[4].value.replace("27001:2022", "27001:2013")
    workbook.save(path)
    workbook.close()
    report = run_audit(snapshots)
    assert report["coverage"]["controls_with_public_ids"] == 0
    assert report["identifier_audit_passed"] is False
    assert report["sources"]["nist_informative_references"]["ignored_other_iso_27001_editions"] == [
        "2013"
    ]


def test_missing_public_mapping_is_reported_not_invented(snapshots):
    from openpyxl import load_workbook

    _, path, _ = snapshots
    workbook = load_workbook(path)
    workbook["CSF 2.0"].delete_rows(2)
    workbook.save(path)
    workbook.close()
    report = run_audit(snapshots)
    assert report["coverage"]["controls_with_public_ids"] == 25
    assert report["coverage"]["missing_public_identifiers"] == ["A.6.1"]
    assert report["identifier_audit_passed"] is False


@pytest.mark.parametrize("source", ["iso", "nist"])
def test_changed_snapshot_hash_is_rejected_before_audit(snapshots, source):
    iso, nist, folder = snapshots
    kwargs = {f"expected_{source}_sha256": "0" * 64}
    with pytest.raises(ValueError, match="SHA-256"):
        audit(iso, nist, catalog_root=folder, **kwargs)


def test_frozen_iso_reference_under_revision_and_missing_replacement_are_explicit(snapshots):
    report = run_audit(snapshots)
    standard = {row["reference"]: row for row in report["standard_metadata"]}
    old = standard["ISO/IEC 27007:2020"]
    assert old["currentStage"] == 9092 and old["project_reference_retained"]
    assert old["version_notice"] == "PROJECT_REFERENCE_UNDER_REVISION"
    candidate = old["replacement_metadata"][0]
    assert candidate["reference"] == "ISO/IEC DIS 27007"
    assert candidate["currentStage"] == 4060 and candidate["publicationDate"] is None
    assert standard["ISO/IEC 27002:2022"]["replacement_metadata"] == [
        {"id": 94703, "metadata_found": False}
    ]
    assert report["sources"]["nist_informative_references"]["official_nist_publication"] is False
    assert (
        report["sources"]["nist_informative_references"]["mapping_correctness_endorsed_by_nist"]
        is False
    )


def test_revision_stage_does_not_mean_withdrawal(snapshots):
    iso, _, _ = snapshots
    data = [json.loads(line) for line in iso.read_text(encoding="utf8").splitlines()]
    next(row for row in data if row["reference"] == "ISO/IEC 27007:2020")["currentStage"] = 9599
    iso.write_text("\n".join(json.dumps(row) for row in data), encoding="utf8")
    old = next(
        row
        for row in run_audit(snapshots)["standard_metadata"]
        if row["reference"] == "ISO/IEC 27007:2020"
    )
    assert old["version_notice"] == "HISTORICAL_WITHDRAWN_REFERENCE_REQUIRES_REVIEW"


def test_rubric_reference_cannot_point_to_another_control(snapshots):
    _, _, folder = snapshots
    path = folder / "criteria.yaml"
    data = json.loads(path.read_bytes())
    data[0]["source_ref"]["reference"] = "A.8.32"
    path.write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(ValueError, match="rubric"):
        run_audit(snapshots)


def test_expected_hashes_accept_the_exact_frozen_sources(snapshots):
    iso, nist, folder = snapshots
    report = audit(
        iso,
        nist,
        catalog_root=folder,
        expected_iso_sha256=hashlib.sha256(iso.read_bytes()).hexdigest(),
        expected_nist_sha256=hashlib.sha256(nist.read_bytes()).hexdigest(),
    )
    assert report["identifier_audit_passed"]


def test_public_snapshot_records_exact_source_hashes_and_no_normative_content():
    path = ROOT / "docs/standards/ac03-public-reference-audit-1211.json"
    report = json.loads(path.read_bytes())
    assert report["protocol"] == "ac03-public-reference-audit-v1"
    assert report["sources"]["iso_open_data"]["sha256"] == (
        "fffe9668a8e7722521fd1b0cbfc5672eff173d5dcd92987e4afb8551fb834690"
    )
    assert report["sources"]["nist_informative_references"]["sha256"] == (
        "08fbe01569876ea7d98e25e3e71eebce2e2325a7280994b36a36fc8a99f55e7a"
    )
    assert report["coverage"]["controls_with_public_ids"] == 26
    assert len(report["mappings"]) == 26
    assert all(row["public_identifier_references"] for row in report["mappings"])
    assert report["ac03_full_acceptance_met"] is False
    assert all("title" not in row and "scope" not in row for row in report["standard_metadata"])
