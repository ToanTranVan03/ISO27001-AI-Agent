import hashlib
import json
import subprocess
from datetime import datetime, timedelta

import pytest

from evidence_collectors import a88_daily_inventory as daily
from evidence_collectors import a88_repeat_inventory as inventory


@pytest.fixture
def baseline():
    catalog = [{"id": "LAB-FIXTURE"}]
    return {
        **dict.fromkeys(inventory.BASELINE_FIELDS, "fixture"),
        "control_id": "A.8.8",
        "container_id": "fixture-container",
        "image_digest": "fixture-image",
        "advisory_sha256": hashlib.sha256(json.dumps(catalog, sort_keys=True).encode()).hexdigest(),
        "raw_probe": {"asset_id": "fixture-asset", "observed_at": "2026-11-29T12:00:00Z"},
    }


def report_for(baseline, observed, *, purpose="collection", asset="fixture-asset"):
    return {
        **{key: baseline[key] for key in inventory.BASELINE_FIELDS},
        "kind": inventory.REPORT_KIND,
        "purpose": purpose,
        "profile": "mixed",
        "periodicity_verified": False,
        "baseline_sha256": inventory.BASELINE_SHA,
        "raw_probe": {
            "asset_id": asset,
            "observed_at": observed,
            "control_id": "A.8.8",
            "collection_errors": [],
            "observations": {
                "inventory": "fixture-package\t1.0",
                "inventory_rc": 0,
                "advisory_catalog": [{"id": "LAB-FIXTURE"}],
            },
        },
    }


def test_future_and_waiting_periods(tmp_path, baseline):
    first = daily.PERIODS[0]
    before = daily.tracking(tmp_path, baseline, first - daily.WINDOW - timedelta(seconds=1))
    assert [row.status for row in before] == [daily.UPCOMING] * 4
    after = daily.tracking(tmp_path, baseline, first + daily.WINDOW + timedelta(seconds=1))
    assert [row.status for row in after] == [daily.WAITING] + [daily.UPCOMING] * 3
    assert after[0].note == "Đã qua cửa sổ thu."


def test_tracking_real_time_schedule_and_smoke(tmp_path, baseline):
    on_time, _ = inventory.save_report(report_for(baseline, "2026-12-02T06:15:00Z"), tmp_path)
    outside, _ = inventory.save_report(report_for(baseline, "2026-12-02T05:44:59Z"), tmp_path)
    smoke, _ = inventory.save_report(
        report_for(baseline, "2026-12-03T06:00:00Z", purpose="smoke"), tmp_path,
    )
    rows = daily.tracking(tmp_path, baseline, daily.PERIODS[1] + timedelta(minutes=20))
    by_file = {row.report: row for row in rows if row.report}
    assert by_file[on_time.name].status == daily.ON_TIME
    assert by_file[on_time.name].observed_at.hour == 13
    assert by_file[outside.name].status == daily.OUTSIDE
    assert by_file[smoke.name].status == daily.OUTSIDE
    assert rows[-3].status == daily.WAITING


@pytest.mark.parametrize(
    ("observed", "status"),
    [
        ("2026-12-06T11:59:59Z", daily.OUTSIDE),
        ("2026-12-06T12:00:00Z", daily.ON_TIME),
        ("2026-12-06T12:15:00Z", daily.ON_TIME),
        ("2026-12-06T12:30:00Z", daily.ON_TIME),
        ("2026-12-06T12:30:01Z", daily.OUTSIDE),
        ("2026-12-06T06:00:00Z", daily.OUTSIDE),
    ],
)
def test_sunday_schedule_classifies_observed_time_separately(tmp_path, baseline, observed, status):
    path, _ = inventory.save_report(report_for(baseline, observed), tmp_path)
    period = daily.SUNDAY_PERIODS[0]
    now = period + timedelta(hours=1)
    rows = daily.tracking(tmp_path, baseline, now, daily.SUNDAY_PERIODS)
    by_file = {row.report: row for row in rows}
    assert by_file[path.name].status == status
    assert by_file[path.name].period == (period if status == daily.ON_TIME else None)
    assert daily.read_row(path, baseline, now).status == daily.OUTSIDE


def test_tracking_rejects_duplicate_observation_extra_report_and_wrong_asset(tmp_path, baseline):
    first = report_for(baseline, "2026-12-02T05:50:00Z")
    original, digest = inventory.save_report(first, tmp_path)
    duplicate = tmp_path / "a88-inventory-00-copy.json"
    duplicate.write_bytes(original.read_bytes())
    duplicate.with_suffix(".sha256").write_text(f"{digest}  {duplicate.name}\n", encoding="ascii")
    same_period, _ = inventory.save_report(report_for(baseline, "2026-12-02T06:02:00Z"), tmp_path)
    wrong_asset, _ = inventory.save_report(
        report_for(baseline, "2026-12-03T06:00:00Z", asset="wrong-asset"), tmp_path,
    )
    rows = daily.tracking(tmp_path, baseline, daily.PERIODS[1] + timedelta(minutes=20))
    by_file = {row.report: row for row in rows if row.report}
    assert by_file[original.name].status == daily.ON_TIME
    for rejected, message in [
        (duplicate, "Trùng mã tài sản"),
        (same_period, "đã có báo cáo"),
        (wrong_asset, "khác baseline"),
    ]:
        assert by_file[rejected.name].status == daily.REJECTED
        assert message in by_file[rejected.name].note


def test_rejects_hash_mismatch_and_keeps_corrupt_report(tmp_path, baseline):
    broken = tmp_path / "a88-inventory-unreadable.json"
    broken.write_bytes(b"not JSON")
    path, _ = inventory.save_report(report_for(baseline, "2026-12-02T06:00:00Z"), tmp_path)
    path.write_bytes(path.read_bytes() + b" ")
    rows = daily.tracking(tmp_path, baseline, daily.PERIODS[0])
    assert broken.read_bytes() == b"not JSON"
    assert [row.status for row in rows].count(daily.REJECTED) == 2
    assert any("SHA-256" in row.note for row in rows)


@pytest.mark.parametrize("periods", [daily.PERIODS, daily.SUNDAY_PERIODS])
def test_collect_refuses_second_report_before_docker(tmp_path, baseline, monkeypatch, periods):
    class FixedClock(datetime):
        @classmethod
        def now(cls, zone):
            return periods[0].astimezone(zone)

    checks = []
    monkeypatch.setattr(daily, "datetime", FixedClock)
    monkeypatch.setattr(daily, "check_docker", checks.append)
    monkeypatch.setattr(inventory, "collect", lambda base, purpose: report_for(
        base, periods[0].isoformat(), purpose=purpose,
    ))
    path, digest = daily.collect_daily(tmp_path, baseline, periods)
    assert path.with_suffix(".sha256").read_text().split() == [digest, path.name]
    with pytest.raises(ValueError, match="bỏ lượt thu trùng"):
        daily.collect_daily(tmp_path, baseline, periods)
    assert checks == [baseline]
    assert list(tmp_path.glob(".collect-*.lock")) == []


@pytest.mark.parametrize(
    ("info_error", "inspection", "reason"),
    [
        (subprocess.CalledProcessError(1, ["docker", "info"]), b"", "Docker chưa sẵn sàng"),
        (None, b"fixture-container fixture-image false", "đang tắt"),
        (None, b"wrong-container fixture-image true", "Sai tài sản"),
    ],
)
def test_docker_errors(monkeypatch, baseline, info_error, inspection, reason):
    def docker(command, *_args):
        if command == "info":
            if info_error:
                raise info_error
            return b"fixture-version"
        return inspection

    monkeypatch.setattr(inventory, "docker", docker)
    with pytest.raises(ValueError, match=reason):
        daily.check_docker(baseline)
