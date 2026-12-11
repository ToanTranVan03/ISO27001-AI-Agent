"""Offline checks for the comparison mapping; not measurements of a real lab."""

import base64
import hashlib
import json
import re
from pathlib import Path

import pytest

from scripts.compare_linux_write_access import comparable, protocol, reference_status, render


@pytest.mark.parametrize(
    ("code", "out", "err", "expected"),
    [
        (0, "", "", "Compliant"),
        (0, "/target\n", "", "Non-Compliant"),
        (1, "", "Permission denied", "Insufficient Evidence"),
        (0, "", "warning", "Insufficient Evidence"),
        (0, "/different\n", "", "Insufficient Evidence"),
    ],
)
def test_reference_mapping(code, out, err, expected):
    assert reference_status(dict(returncode=code, stdout=out, stderr=err), "/target") == expected


def test_uncheckable_or_changing_state_excluded_from_denominator():
    agent = dict(compliance_status="Compliant", validated_evidence_ids=["e1"])
    reference = dict(decision="Compliant")
    assert comparable(agent, reference, True)
    assert not comparable(agent, reference, False)
    assert not comparable(agent, dict(decision="Insufficient Evidence"), True)
    assert not comparable(dict(compliance_status="Compliant"), reference, True)


def test_protocol_locks_narrow_property_and_does_not_claim_scanner_or_experts():
    frozen = protocol()
    assert frozen["criterion"] == "installation_restricted"
    assert frozen["read_only"] is True
    assert len(frozen["paths"]) == 2
    assert "not a Lynis/OpenSCAP" in frozen["check_id_origin"]
    assert "A.8.8" in frozen["scope"]


def test_saved_real_measurements_bind_model_sources_and_independent_reads(tmp_path):
    page = Path("docs/a8-results/linux-write-comparison-1211.html").read_text(encoding="utf-8")
    artifacts = json.loads(re.search(r'id="archived-files">(.*?)</script>', page, re.S)[1])
    raw = {}
    for name, item in artifacts.items():
        raw[name] = base64.b64decode(item["base64"], validate=True)
        assert hashlib.sha256(raw[name]).hexdigest() == item["sha256"]
        (tmp_path / name).write_bytes(raw[name])
    # A recipient can rebuild the page from saved bytes, without Docker/LLM/work/.
    rebuilt = tmp_path / "report.html"
    render(tmp_path, rebuilt)
    assert rebuilt.read_text(encoding="utf-8") == page
    report = json.loads(raw["comparison.json"])
    env = json.loads(raw["environment.json"])
    assert (
        hashlib.sha256(raw["measurement-runner.py"]).hexdigest()
        == (env["implementation_sha256"]["scripts/compare_linux_write_access.py"])
    )
    assert report["matches"] == report["comparable_cases"] == 2
    assert report["expert_a88_valid_labels"] == 0 and report["checklist_pass"] == 11
    for row in report["cases"]:
        case = row["case"]
        agent = json.loads(raw[f"{case}-agent.json"])
        source = json.loads(raw[f"{case}-agent-source.json"])
        calls = json.loads(raw[f"{case}-ollama.json"])
        independent = json.loads(raw[f"{case}-find.json"])
        assert (
            hashlib.sha256(raw[f"{case}-agent-source.json"]).hexdigest() == agent["source_sha256"]
        )
        assert row["stat_before"]["stdout"] == row["stat_after"]["stdout"]
        assert calls and all(c["http_status"] == 200 for c in calls)
        proposal = json.loads(calls[0]["response"]["message"]["content"])
        assert proposal["status"] == agent["compliance_status"] == independent["decision"]
        assert agent["run_id"] == row["run_id"]
        assert source["asset_id"] == report["asset_id"]
        assert agent["validated_evidence_ids"] == [agent["source_id"]]
        assert "find" not in calls[0]["request"]["messages"][-1]["content"].lower()
