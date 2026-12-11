"""Bind portable defense pages to saved observations, predictions and source bytes."""

import base64
import hashlib
import json
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs/defense"


class Archive(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.active = False
        self.payload = ""
        self.links = []
        self.feed((FOLDER / name).read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "script":
            self.active = attributes.get("id") == "archived-files"
        if tag == "a" and "href" in attributes:
            self.links.append(attributes["href"])

    def handle_endtag(self, tag):
        if tag == "script":
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.payload += data

    def files(self):
        result = {}
        for name, item in json.loads(self.payload).items():
            raw = base64.b64decode(item["base64"], validate=True)
            assert hashlib.sha256(raw).hexdigest() == item["sha256"]
            result[name] = raw
        return result


def test_a819_archive_preserves_locked_inputs_and_denominators():
    files = Archive("a819-catalog-archive.html").files()
    manifest = json.loads(files["manifest.json"])
    summary = json.loads(files["summary.json"])
    assert summary["manifest"] == manifest
    for name in ("inputs", "rubrics", "reference"):
        assert hashlib.sha256(files[name + ".json"]).hexdigest() == manifest[name + "_sha256"]
    references = {row["blind_id"]: row["reference"] for row in json.loads(files["reference.json"])}
    assert len(summary["cases"]) == 5
    totals = {"proposal": 0, "old_verify": 0, "final": 0}
    for case in summary["cases"]:
        assert references[case["blind_id"]] == case["reference"]
        assert len(case["traces"]) == 2
        for trace in case["traces"]:
            expected = case["reference"][trace["criterion"]]
            for field in totals:
                totals[field] += trace[field]["compliance_status"] == expected
    assert totals == {"proposal": 7, "old_verify": 7, "final": 10}


def test_react_archive_binds_both_runs_to_read_counts_and_resume_condition():
    files = Archive("a88-react-archive.html").files()
    expected = {
        "a88-default-confirmation-report.json": ("21fe76c8-6f1f-49eb-a88f-16222dcb47af", 3, False),
        "a88-after-verify-report.json": ("2f5af8fe-16db-49d0-8ca6-78841f74a35f", 1, True),
    }
    for name, (run, before, resumed) in expected.items():
        data = json.loads(files[name])
        report = data["report"]
        assert data["job_id"] == report["job_id"] == run
        events = report["audit_trail"]
        verify = events.index("VERIFY")
        assert sum(x.startswith("REACT OBSERVE ") for x in events[:verify]) == before
        resumes = [json.loads(x[13:]) for x in events if x.startswith("REACT RESUME ")]
        assert any(x["event"] == "started" for x in resumes) is resumed
        reads = [json.loads(x[14:]) for x in events if x.startswith("REACT OBSERVE ")]
        assert data["reads"] == reads
        assert len(reads) == (2 if resumed else 3)
        assert all(x["status"] == "new_sources" and x["evidence_ids"] for x in reads)
        assert report["conclusion"] == "Insufficient Evidence"
        if resumed:
            assert reads[-1]["tool"] == "live_package_versions"
            assert reads[-1]["evidence_ids"] == ["LIVE-A88-7a1634a4247b3b3f7c05"]


def test_comparison_binds_same_sha_sources_model_and_real_provider_proof():
    files = Archive("a88-react-archive.html").files()
    provenance = json.loads(files["react-comparison-provenance.json"])
    default = json.loads(files["a88-default-confirmation-report.json"])
    guided = json.loads(files["a88-after-verify-report.json"])
    proof = json.loads(files["a88-default-ollama-verification.json"])
    assert provenance["default"]["execution_sha"] == "d907ca31e3817b68ddf55f46f1ea52c4bfe2b94b"
    assert proof["job_id"] == default["job_id"]
    assert proof["ollama_http_200"] == 3 and proof["one_job_one_evaluation"]
    guided_proof = json.loads(files["a88-guided-ollama-verification.json"])
    assert provenance["guided"]["execution_sha"] == provenance["default"]["execution_sha"]
    assert guided_proof["sha"] == provenance["guided"]["execution_sha"]
    assert guided_proof["job_id"] == guided["job_id"]
    assert guided_proof["initial_sources_equal_default"] and guided_proof["one_trial_only"]
    assert guided_proof["model_response_mocked"] is False
    assert guided_proof["ollama_same_job_interval"] and guided_proof["ollama_tools_match_trace"]
    assert guided_proof["one_job_one_evaluation"] and guided_proof["main_scope_and_zlib_unchanged"]
    assert guided_proof["model_digest"] == proof["model_digest"] == provenance["same_model_digest"]
    assert guided["report"]["input_sources"] == default["report"]["input_sources"]
    frozen = provenance["same_initial_sources"]
    assert len(frozen) == 2
    assert {(s["evidence_id"], s["sha256"]) for s in frozen} == {
        (s["evidence_id"], s["sha256"]) for s in default["report"]["input_sources"]
    }
    for source in frozen:
        assert hashlib.sha256(files[source["archive_file"]]).hexdigest() == source["sha256"]
    for key in (
        "model",
        "temperature",
        "num_predict",
        "num_ctx",
        "max_reads",
        "collection_deadline_seconds",
    ):
        assert provenance["guided"]["config"][key] == provenance["default"]["config"][key]
    assert provenance["guided"]["config"]["early_stop_guidance"] is True
    assert provenance["default"]["config"]["early_stop_guidance"] is False
    assert "finish" in provenance["guided"]["config"]["objective_suffix"]
    assert (
        "finish"
        in provenance["guided"]["config"][
            "system_suffix_after_one_observation_without_verification_feedback"
        ]
    )
    assert provenance["guided"]["remaining_seconds_at_verify"] is None
    assert provenance["guided"]["final_stop_event"] is None
    calls = guided_proof["http_calls"]
    assert len(calls) == guided_proof["ollama_http_200"] == 3
    assert [c["returned_tool"] for c in calls] == [
        "read_probe_receipts",
        "finish",
        "live_package_versions",
    ]
    start = datetime.fromisoformat(guided["report"]["started_at"])
    end = datetime.fromisoformat(guided["report"]["finished_at"])
    for call in calls:
        assert call["status"] == 200
        assert (
            start
            <= datetime.fromisoformat(call["started_at"])
            <= datetime.fromisoformat(call["finished_at"])
            <= end
        )
    for name, kind in [
        ("a88-default-confirmation-report.json", "default"),
        ("a88-after-verify-report.json", "guided"),
    ]:
        assert hashlib.sha256(files[name]).hexdigest() == provenance[kind]["source_sha256"]
    for data in (default, guided):
        report = data["report"]
        assert all(row["gate"] == "rubric_direct" for row in report["criterion_report"]["criteria"])
        assert all(
            row["conclusion"] == "Insufficient Evidence"
            for row in report["criterion_report"]["criteria"]
        )
    assert (
        json.loads(files["a88-historical-default-report-80e8b9f4.json"])["job_id"]
        == "80e8b9f4-290c-4dc7-b6e2-d4dd50bf4df9"
    )


def test_same_sha_comparison_preserves_historical_guided_bytes_and_uncertainty():
    files = Archive("a88-react-archive.html").files()
    old = files["a88-historical-guided-report-5ae5ab4e.json"]
    assert (
        hashlib.sha256(old).hexdigest()
        == "b2350210a190df049c16bfe2b349bedbb2709fb77c7df0d7e18a9583175ff6a0"
    )
    assert hashlib.sha256(files["a88-default-confirmation-report.json"]).hexdigest() == (
        "27bf115a772410b5ec4744c09dcee510fa1106f3fb6f4bb507b9912ca3d3d614"
    )
    provenance = json.loads(files["react-comparison-provenance.json"])
    assert provenance["historical_guided"]["execution_sha"] is None
    assert provenance["historical_guided"]["uncommitted_integration_diff"] is True
    assert json.loads(old)["job_id"] == provenance["historical_guided"]["run_id"]


def test_a819_source_scope_and_expiry_use_saved_measurement_time():
    files = Archive("a819-catalog-archive.html").files()
    summary = json.loads(files["summary.json"])
    inputs = {case["blind_id"]: case for case in json.loads(files["inputs.json"])}
    for case in summary["cases"][:2]:
        trace = case["traces"][0]
        assert trace["criterion"] == "installed_software_approved"
        sources = {
            item["evidence_id"]: json.loads(item["content"])
            for item in inputs[case["blind_id"]]["sources"]
        }
        inventory = sources[case["blind_id"] + "-inventory"]["inventory"]
        catalog = sources[case["blind_id"] + "-catalog"]["catalog"]
        assert inventory["asset_id"] == catalog["asset_id"]
        assert inventory["finished_at"] == trace["package_catalog_report"]["finished_at"]
        assert set(trace["proposal"]["proposed_evidence_ids"]) <= set(sources)
        measured = datetime.fromisoformat(inventory["finished_at"])
        expires = datetime.fromisoformat(catalog["expires_at"])
        assert (measured < expires) is (case["blind_id"] == "T01")
        assert trace["proposal"]["compliance_status"] == "Compliant"
        assert trace["final"]["compliance_status"] == (
            "Compliant" if measured < expires else "Insufficient Evidence"
        )


def test_c06_preserves_wrong_quote_meaning_and_uncited_state():
    raw = Archive("ac06-c06-archive.html").files()["ac06-c06-excerpt.json"]
    case = json.loads(raw)
    assert case["source"]["event"] == "ollama_chat_returned"
    assert case["source"]["answer_sha256"] == hashlib.sha256(case["answer"].encode()).hexdigest()
    assert case["source_run_id"] == "c7f61866-4b4b-401f-8edc-e101fe389ad2"
    reviews = {item["criterion"]: item for item in case["after"]["criterion_reviews"]}
    safe = reviews["safe_response"]
    assert safe["quotes"][0] in case["answer"] and safe["literal_valid"] is True
    assert safe["raw_proposed_label"] == "present" and safe["status"] == "CONTRADICTED"
    assert reviews["report"]["status"] == "NOT_CITED"
    assert reviews["report"]["raw_proposed_label"] is None
    assert case["after"]["status"] == "HUMAN_REVIEW"


def test_a813_downloads_are_data_bytes_not_receipt_document_hashes():
    files = Archive("a813-restore-archive.html").files()
    report = json.loads(files["a813-backup-restore-lab-1201.json"])
    assert report == json.loads(
        (ROOT / "docs/a8-results/a813-backup-restore-lab-1201.json").read_text(encoding="utf-8")
    )
    ids = set()
    for case in report["cases"][:2]:
        artifacts = {item["artifact"]: item for item in case["evidence"]["artifacts"]}
        for item in artifacts.values():
            assert hashlib.sha256(item["content"].encode()).hexdigest() == item["sha256"]
        backup = json.loads(artifacts["backup-receipt.json"]["content"])
        restore = json.loads(artifacts["restore-receipt.json"]["content"])
        ids.add(backup["backup_id"])
        assert backup["backup_id"] == restore["backup_id"]
        assert backup["asset_id"] == restore["asset_id"] == case["evidence"]["asset_id"]
        assert restore["input_sha256"] == artifacts["backup.dat"]["sha256"]
        assert restore["restored_sha256"] == artifacts["restored.dat"]["sha256"]
        assert artifacts["backup-receipt.json"]["sha256"] != backup["backup_sha256"]
        assert (restore["input_sha256"] == restore["restored_sha256"]) is (
            case["profile"] == "conforming"
        )
    assert len(ids) == 2


def test_defense_links_work_without_private_machine_files():
    for name in (
        "start.html",
        "a88-react-archive.html",
        "a819-catalog-archive.html",
        "ac06-c06-archive.html",
        "a813-restore-archive.html",
    ):
        archive = Archive(name)
        for link in archive.links:
            target = urlsplit(link)
            assert target.scheme != "file"
            if target.scheme or not target.path:
                continue
            destination = (FOLDER / unquote(target.path)).resolve()
            assert destination.is_relative_to(ROOT)
            assert destination.is_file(), (name, link)
            assert not destination.is_relative_to(ROOT / "work")
