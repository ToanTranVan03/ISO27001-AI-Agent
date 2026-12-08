import hashlib
import json
from pathlib import Path

import pytest

from agent_core.a819_catalog import verify_package
from scripts.a819_qwen_replay import PACKAGE_CHECK, lock_cases, project_case, read_bundle, replay, replay_saved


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


@pytest.mark.parametrize(("case", "policy", "expected"), [
    ("approved", "approved-v1", "Compliant"),
    ("expired-catalog", "expired-v1", "Insufficient Evidence"),
    ("outside-list", "restricted-v1", "Non-Compliant"),
])
def test_verify_rechecks_archived_catalog_on_the_original_measurement(sealed_bundle, case, policy, expected):
    directory, receipt = sealed_bundle
    data, _ = read_bundle(directory, receipt)
    sources, provenance = project_case(data, case, policy, "S00")
    proposal = {"compliance_status": "Compliant", "confidence": 1.0, "rationale": "Proposed",
                "proposed_evidence_ids": ["S00-inventory", "S00-catalog"]}
    replayed = replay_saved({"criterion": PACKAGE_CHECK, "proposal": proposal, "final": {}}, sources, provenance)
    assert replayed["proposal"] == proposal
    assert replayed["final"]["compliance_status"] == expected
    assert replayed["package_catalog_report"]["finished_at"] == data["package-inventory.json"]["finished_at"]
    assert replayed["package_catalog_report"]["catalogs"][0]["eligible"] == (expected != "Insufficient Evidence")


def test_verify_preserves_the_independent_rights_criterion(sealed_bundle):
    directory, receipt = sealed_bundle
    data, _ = read_bundle(directory, receipt)
    sources, provenance = project_case(data, "expired-catalog", "expired-v1", "S00")
    proposal = {"compliance_status": "Compliant", "confidence": 1.0, "rationale": "Proposed",
                "proposed_evidence_ids": ["S00-probe"]}
    replayed = replay_saved({"criterion": "installation_restricted", "proposal": proposal, "final": {}},
                            sources, provenance)
    assert replayed["final"]["compliance_status"] == "Compliant"
    assert replayed["package_catalog_report"] is None


def test_verify_uses_the_valid_catalog_and_traces_the_excluded_source(sealed_bundle):
    directory, receipt = sealed_bundle
    data, _ = read_bundle(directory, receipt)
    sources, _ = project_case(data, "expired-catalog", "expired-v1", "S00")
    replacement, _ = project_case(data, "approved", "approved-v1", "S01")
    catalog = next(source for source in replacement if source["evidence_id"] == "S01-catalog")
    report = verify_package(sources + [catalog], "Insufficient Evidence", invalid_citations=False)
    assert report["conclusion"] == "Compliant"
    assert report["evidence_ids"] == ["S00-inventory", "S01-catalog"]
    assert [entry["eligible"] for entry in report["catalogs"]] == [False, True]


def test_verify_does_not_apply_a_catalog_to_another_asset(sealed_bundle):
    directory, receipt = sealed_bundle
    data, _ = read_bundle(directory, receipt)
    sources, _ = project_case(data, "approved", "approved-v1", "S00")
    catalog = next(source for source in sources if source["evidence_id"] == "S00-catalog")
    payload = json.loads(catalog["content"])
    payload["catalog"]["asset_id"] = "unrelated-asset"
    catalog["content"] = json.dumps(payload)
    report = verify_package(sources, "Compliant", invalid_citations=False)
    assert report["conclusion"] == "Insufficient Evidence"
    assert report["catalogs"][0]["eligible"] is False
