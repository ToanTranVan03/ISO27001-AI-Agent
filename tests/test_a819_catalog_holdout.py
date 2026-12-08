import json

import pytest

from agent_core.a819_catalog import verify_package
from scripts.a819_catalog_holdout import BEFORE_END, END, prepare, sealed_inputs
from scripts.a819_qwen_replay import PACKAGE_CHECK


def test_boundary_pair_changes_only_the_measurement_time(tmp_path):
    directory = tmp_path / "locked"
    prepare(directory)
    data, _ = sealed_inputs(directory)
    first, second = data["inputs"][:2]
    before = [json.loads(item["content"]) for item in first["sources"]]
    at = [json.loads(item["content"]) for item in second["sources"]]
    assert before[0]["inventory"].pop("finished_at") == BEFORE_END
    assert at[0]["inventory"].pop("finished_at") == END
    assert before == at
    assert first["blind_id"] != second["blind_id"]
    assert all(set(row) == {"blind_id", "sources", "provenance"} for row in data["inputs"])
    assert all('reference' not in item["content"] for row in data["inputs"] for item in row["sources"])


def test_manifest_detects_changed_measurements(tmp_path):
    directory = tmp_path / "locked"
    prepare(directory)
    path = directory / "inputs.json"
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Frozen inputs SHA-256 changed"):
        sealed_inputs(directory)


def test_new_set_still_distinguishes_expiry_scope_and_version(tmp_path):
    directory = tmp_path / "locked"
    prepare(directory)
    data, _ = sealed_inputs(directory)
    results = [verify_package(row["sources"], "Compliant", invalid_citations=False) for row in data["inputs"]]
    assert [item["conclusion"] for item in results] == [
        row["reference"][PACKAGE_CHECK] for row in data["reference"]
    ]
    assert [item["catalogs"][0]["eligible"] for item in results] == [True, False, False, False, True]
