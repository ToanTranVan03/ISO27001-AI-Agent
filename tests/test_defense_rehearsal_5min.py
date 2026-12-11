"""Tests for A5: 5 offline defense HTML SHA-256 verification and 5-minute rehearsal script."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from scripts.rehearse_5min_defense import (
    OFFLINE_PAGES,
    ROOT,
    run_rehearsal,
    verify_defense_archives,
)


def test_verify_defense_archives_validates_all_5_pages_and_embedded_hashes() -> None:
    report = verify_defense_archives()
    assert report["passed"] is True
    assert report["errors"] == []
    assert report["pages_checked"] == len(OFFLINE_PAGES) == 5
    by_name = {page["file"]: page for page in report["pages"]}
    assert set(by_name) == set(OFFLINE_PAGES)
    assert all(len(page["sha256"]) == 64 for page in report["pages"])
    # Archived data pages must have verified embedded base64 payloads.
    assert by_name["a88-react-archive.html"]["embedded_artifacts_verified"] >= 2
    assert by_name["a819-catalog-archive.html"]["embedded_artifacts_verified"] >= 3
    assert by_name["ac06-c06-archive.html"]["embedded_artifacts_verified"] >= 1
    assert by_name["a813-restore-archive.html"]["embedded_artifacts_verified"] >= 1


def test_non_interactive_rehearsal_reports_budget_and_overtime() -> None:
    on_budget = run_rehearsal(
        speaker="Test Presenter",
        simulate=True,
        segment_seconds=[30.0, 55.0, 55.0, 55.0, 45.0, 40.0],
    )
    assert on_budget["is_simulated_timing"] is True
    assert on_budget["total_seconds"] == 280.0
    assert on_budget["within_5min_budget"] is True
    assert on_budget["overtime_seconds"] == 0.0
    assert len(on_budget["report_sha256"]) == 64

    overtime = run_rehearsal(
        speaker="Test Presenter",
        simulate=True,
        segment_seconds=[45.0, 70.0, 65.0, 65.0, 50.0, 45.0],
    )
    assert overtime["total_seconds"] == 340.0
    assert overtime["within_5min_budget"] is False
    assert overtime["overtime_seconds"] == 40.0


def test_rehearse_cli_non_interactive_writes_signed_json(tmp_path: Path) -> None:
    out_file = tmp_path / "rehearsal-log.json"
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "rehearse_5min_defense.py"),
            "--non-interactive",
            "--simulate",
            "--speaker",
            "CLI Test",
            "--output",
            str(out_file),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    saved = json.loads(out_file.read_text(encoding="utf-8"))
    assert saved["protocol"] == "defense-rehearsal-5min-v1"
    assert saved["is_simulated_timing"] is True
    assert saved["within_5min_budget"] is True
    assert saved["archives_verified"]["passed"] is True
    assert len(saved["report_sha256"]) == 64
