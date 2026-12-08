import hashlib
import json
from pathlib import Path

import pytest

from scripts.a819_qwen_replay import PACKAGE_CHECK, lock_cases, project_case, read_bundle, replay


@pytest.fixture
def sealed_bundle(tmp_path):
    archive = Path(__file__).resolve().parents[1] / "docs/a8-results/a819-package-permissions-1201"
    sources = []
    for name in ("report.json", "lab-catalog.json", "package-inventory.json", "write-probes.json"):
        raw = (archive / name).read_bytes().replace(b"\r\n", b"\n")
        (tmp_path / name).write_bytes(raw)
        sources.append({"name": name, "sha256": hashlib.sha256(raw).hexdigest()})
    inventory = json.loads((tmp_path / "package-inventory.json").read_bytes())
    receipt = tmp_path / "receipt.json"
    receipt.write_text(json.dumps({"scope": "SYNTHETIC_ISOLATED_TEST_ONLY", "sources": sources,
                                   "package": {"asset_id": inventory["asset_id"]}}), encoding="utf-8")
    return tmp_path, receipt


def test_approved_source_hash_is_required(sealed_bundle):
    directory, receipt = sealed_bundle
    read_bundle(directory, receipt)
    target = directory / "lab-catalog.json"
    target.write_bytes(target.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="SHA-256 mismatch: lab-catalog.json"):
        read_bundle(directory, receipt)


def test_blinding_retains_observations_and_keeps_answers_in_the_lock(sealed_bundle):
    directory, receipt = sealed_bundle
    data, hashes = read_bundle(directory, receipt)
    locked, _ = lock_cases(data, hashes, directory)
    for case in locked:
        sources, provenance = project_case(data, case["case"], case["policy_version"], case["blind_id"])
        observations = [json.loads(source["content"]) for source in sources]
        model_input = json.dumps(observations)
        assert json.dumps(case["case"]) not in model_input
        assert json.dumps(case["policy_version"]) not in model_input
        assert all(key not in model_input for key in ('"reference"', '"expected"', '"criteria"', '"result"', "A819LAB-"))
        assert {record["file"] for record in provenance.values()} == {
            "lab-catalog.json", "package-inventory.json", "write-probes.json",
        }


def test_replay_keeps_model_proposal_separate_from_verify_rejection(monkeypatch):
    class TestClient:
        def __init__(self, **_):
            pass

        def chat(self, **_):
            payload = {"status": "Compliant", "confidence": 0.9, "rationale": "Test",
                       "evidence_ids": ["outside-this-run"]}
            return {"message": {"content": json.dumps(payload)}}

    monkeypatch.setattr("agent_core.graph_builder.ollama.Client", TestClient)
    trace = replay("S01", PACKAGE_CHECK, [{"evidence_id": "S01-inventory", "content": "{}"}], {})
    assert trace["nodes"] == ["PLAN", "COLLECT", "EVALUATE", "VERIFY", "REPORT"]
    assert trace["proposal"]["compliance_status"] == "Compliant"
    assert trace["final"]["compliance_status"] == "Insufficient Evidence"
    assert trace["final"]["validated_evidence_ids"] == []
    assert "VERIFY (REJECTED UNKNOWN EVIDENCE IDS)" in trace["final"]["audit_trail"]
