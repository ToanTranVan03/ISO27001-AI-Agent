import json
import time

from agent_core import react_collection
from backend import database


def source(identity, filename):
    return dict(
        evidence_id=identity,
        sha256_hash="a" * 64,
        evidence_type="EVID_PROBE",
        content=json.dumps(dict(source_kind="USER_PROVIDED_WEB_SOURCE", file=filename)),
    )


def test_resume_keeps_equal_bytes_under_distinct_receipt_filenames(monkeypatch):
    backup = source("backup-id", "backup.txt")
    restored = source("restore-id", "restored-after.txt")
    duplicate = source("duplicate-id", "backup.txt")
    monkeypatch.setattr(
        database, "collect_user_evidence", lambda *a: ([backup, restored, duplicate], {})
    )
    state = dict(
        assessment_id="isolated",
        control_id="A.8.13",
        source_mode="user_evidence_only",
        react_tool="read_probe_receipts",
        collected_evidences=[backup],
        react_feedback="missing restore bytes",
        react_deadline=time.monotonic() + 10,
        react_observations=[],
        audit_trail=[],
    )
    result = react_collection.react_observe(state)
    assert [e["evidence_id"] for e in result["collected_evidences"]] == ["backup-id", "restore-id"]
    assert result["react_recheck"]
    assert result["react_observations"][0]["duplicate_evidence_ids"] == [
        "backup-id",
        "duplicate-id",
    ]


def test_unknown_sources_keep_legacy_digest_deduplication():
    assert react_collection.resume_source_key({"sha256_hash": "same"}) == ("same", None)
    assert react_collection.resume_source_key({"sha256_hash": "same", "content": "[]"}) == (
        "same",
        None,
    )
