"""Tests for A1: 56-control enterprise research package, manifest integrity, and SoA flow."""

from __future__ import annotations

import json
from pathlib import Path

from backend.scope56 import build_scope
from evidence_collectors import control_packages
from evidence_collectors.enterprise_56_pack import (
    INTENTIONAL_GAP_CONTROLS,
    SIMULATED_ORIGIN,
    populate_56_manifests,
    verify_full56_soa_flow,
)

ASSESSMENT_ID = "7f7c009b-bdcd-5b33-934e-15251ad2c976"


def test_populate_56_manifests_validates_all_controls_with_zero_issues(tmp_path: Path) -> None:
    report = populate_56_manifests(
        ASSESSMENT_ID,
        root=tmp_path,
        observed_at="2026-12-10T09:00:00+07:00",
    )
    assert report["total_controls_checked"] == 56
    assert len(report["populated_controls"]) == 56
    assert report["controls_with_valid_items"] == 56
    assert report["issue_count"] == 0
    assert report["total_items"] >= 56

    # Check explicit simulated research labeling and SHA-256 in every manifest.
    for control in control_packages.controls():
        cid = control["control_id"]
        folder = tmp_path / ASSESSMENT_ID / cid
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        assert manifest["control_id"] == cid
        assert manifest["sources"]
        for source in manifest["sources"]:
            assert source["origin"] == SIMULATED_ORIGIN
            assert len(source["sha256"]) == 64
            payload = json.loads((folder / source["file"]).read_text(encoding="utf-8"))
            assert payload["is_simulated_research_data"] is True
            assert payload["professional_confirmation"] is False
            assert payload["certification_claim"] is False


def test_preserve_existing_keeps_19_existing_controls_and_fills_37_missing(
    tmp_path: Path,
) -> None:
    controls = control_packages.controls()
    existing_ids = {c["control_id"] for c in controls[:19]}
    missing_ids = {c["control_id"] for c in controls[19:]}
    assert len(existing_ids) == 19 and len(missing_ids) == 37

    # Pre-seed 19 controls with operator/lab records that must NOT be altered.
    saved_bytes: dict[str, bytes] = {}
    for control in controls[:19]:
        cid = control["control_id"]
        folder = tmp_path / ASSESSMENT_ID / cid
        folder.mkdir(parents=True, exist_ok=True)
        operator_file = folder / "operator-original.txt"
        content = (
            f"Operator historical audit record for {cid} preserved verbatim across runs. "
            "Do not overwrite or alter this historical source."
        ).encode()
        operator_file.write_bytes(content)
        saved_bytes[cid] = content
        manifest = {
            "control_id": cid,
            "sources": [
                {
                    "file": "operator-original.txt",
                    "evidence_type": control["expected_evidence_types"][0],
                    "observed_at": "2026-12-01T12:00:00+07:00",
                    "origin": "Operator preserved historical record",
                }
            ],
        }
        (folder / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    report = populate_56_manifests(
        ASSESSMENT_ID,
        root=tmp_path,
        observed_at="2026-12-10T09:00:00+07:00",
        preserve_existing=True,
    )
    assert set(report["preserved_controls"]) == existing_ids
    assert set(report["populated_controls"]) == missing_ids
    assert report["controls_with_valid_items"] == 56
    assert report["issue_count"] == 0

    for cid, original in saved_bytes.items():
        assert (tmp_path / ASSESSMENT_ID / cid / "operator-original.txt").read_bytes() == original


def test_tampering_generated_artifact_is_rejected_by_sha256_check(
    tmp_path: Path, monkeypatch
) -> None:
    populate_56_manifests(
        ASSESSMENT_ID,
        root=tmp_path,
        observed_at="2026-12-10T09:00:00+07:00",
        include_controls={"A.6.2"},
    )
    monkeypatch.setattr(control_packages, "ROOT", tmp_path)
    folder = control_packages.directory(ASSESSMENT_ID, "A.6.2")
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    target = folder / manifest["sources"][0]["file"]
    target.write_text(target.read_text(encoding="utf-8") + "\n", encoding="utf-8")

    check = control_packages.inspect(ASSESSMENT_ID, "A.6.2")
    assert not check["items"]
    assert any("SHA-256" in issue for issue in check["issues"])


def test_full56_soa_readiness_reaches_56_of_56_and_detects_intentional_gaps(
    tmp_path: Path,
) -> None:
    verification = verify_full56_soa_flow(
        ASSESSMENT_ID,
        root=tmp_path,
        observed_at="2026-12-10T09:00:00+07:00",
    )
    assert verification["is_simulated_research_verification"] is True
    assert verification["pack"]["controls_with_valid_items"] == 56
    assert verification["pack"]["issue_count"] == 0

    soa = verification["soa_verification"]
    assert soa["scope_total"] == 56
    assert soa["usable_controls"] == 0
    assert soa["applicability_recorded"] == 0
    assert soa["current_human_reviews"] == 0
    assert soa["ready_controls"] == 0
    assert len(soa["pending_controls"]) == 56
    assert soa["approval_ready"] is False
    assert soa["approval_status"] != "HUMAN_APPROVED_PROJECT_SCOPE"
    for row in verification["scope_export"]["controls"]:
        assert row["is_synthetic"] is True
        assert row["simulated_review"]["is_synthetic"] is True
        assert row["simulated_applicability"]["is_synthetic"] is True
        assert all(e["is_synthetic"] for e in row["evidence"])
    assert soa["conclusion_summary"]["Non-Compliant"] == len(INTENTIONAL_GAP_CONTROLS)

    # Confirm empty state starts at 0 decisions and DRAFT_NOT_APPROVED.
    empty_scope = build_scope(ASSESSMENT_ID, {"controls": []})
    assert empty_scope["acceptance"]["applicability_recorded"] == 0
    assert empty_scope["soa"]["approval"] == "DRAFT_NOT_APPROVED"
