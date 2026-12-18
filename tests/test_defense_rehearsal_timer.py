"""Tests for the 5-minute interactive defense rehearsal timer script."""

from __future__ import annotations

import json
from pathlib import Path

from scripts import rehearse_5min_defense as timer


def test_simulated_rehearsal_produces_valid_sha256_receipt(tmp_path: Path) -> None:
    out = tmp_path / "sim-receipt.json"
    receipt = timer.run_rehearsal(
        output_path=out,
        simulate=True,
        check_archives=True,
        print_fn=lambda _msg: None,
    )
    assert out.is_file()
    assert receipt["timing_mode"] == "SIMULATED_DRY_RUN_NOT_LIVE_REHEARSAL"
    assert receipt["total_budget_seconds"] == 300
    assert receipt["within_total_budget"] is True
    assert receipt["offline_archives_verified"] is True
    assert receipt["offline_pages_checked"] == 6
    assert len(receipt["segments"]) == 5
    assert timer.verify_receipt(out) is True

    # Tampering with elapsed time breaks SHA-256 verification.
    data = json.loads(out.read_text(encoding="utf-8"))
    data["total_elapsed_seconds"] = 1.0
    out.write_text(json.dumps(data), encoding="utf-8")
    assert timer.verify_receipt(out) is False


def test_interactive_rehearsal_uses_real_clock_ticks(tmp_path: Path) -> None:
    out = tmp_path / "live-receipt.json"
    ticks = iter([0.0, 40.0, 40.0, 110.0, 110.0, 180.0, 180.0, 235.0, 235.0, 275.0])
    receipt = timer.run_rehearsal(
        output_path=out,
        simulate=False,
        check_archives=False,
        input_fn=lambda _prompt: "",
        clock_fn=lambda: next(ticks),
        print_fn=lambda _msg: None,
    )
    assert receipt["timing_mode"] == "INTERACTIVE_LIVE_TIMER"
    assert receipt["total_elapsed_seconds"] == 275.0
    assert receipt["within_total_budget"] is True
    assert [s["elapsed_seconds"] for s in receipt["segments"]] == [40.0, 70.0, 70.0, 55.0, 40.0]
    assert timer.verify_receipt(out) is True
