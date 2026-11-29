import hashlib
import json

import pytest

from evidence_collectors import a88_repeat_inventory as inventory


def test_wrong_container_stops_before_probe(monkeypatch):
    calls = []

    def docker(*args):
        calls.append(args)
        return b"another-container same-image"

    monkeypatch.setattr(inventory, "docker", docker)
    with pytest.raises(ValueError, match="Container identity"):
        inventory.collect({"container_id": "approved", "image_digest": "same-image"}, "collection")
    assert [call[0] for call in calls] == ["inspect"]


def test_archive_rejects_same_observation_with_different_purpose_and_timezone(tmp_path):
    legacy = tmp_path / "a88-inventory-smoke-legacy.json"
    legacy.write_text(json.dumps({
        "raw_probe": {"asset_id": "asset", "observed_at": "2026-11-29T12:21:52+00:00"}
    }))
    report = {"purpose": "collection", "raw_probe": {
        "asset_id": "asset", "observed_at": "2026-11-29T19:21:52+07:00"
    }}
    with pytest.raises(ValueError, match="already archived"):
        inventory.save_report(report, tmp_path)
    report["raw_probe"]["observed_at"] = "2026-12-06T19:15:00+07:00"
    output, digest = inventory.save_report(report, tmp_path)
    assert digest == hashlib.sha256(output.read_bytes()).hexdigest()
    assert output.with_suffix(".sha256").read_text().split()[0] == digest
