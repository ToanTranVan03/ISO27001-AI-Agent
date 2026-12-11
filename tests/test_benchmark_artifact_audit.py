"""Exercise the saved-artifact checker with disposable synthetic benchmark files."""

import json
import sys
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest

from compliance_ai import benchmark
from compliance_ai.benchmark import BenchCase
from compliance_ai.rules import Status
from scripts.audit_benchmark_artifacts import audit_paired, audit_run, main


@pytest.fixture
def make_run(monkeypatch, tmp_path):
    policy = next(item for item in benchmark.research_catalog().policies if item.id == "abc")
    monkeypatch.setenv("COMPLIANCE_BENCHMARK_OUTPUT", str(tmp_path / "benchmark"))

    def create(seconds=0):
        cases = [
            BenchCase(
                UUID(int=index + 1),
                UUID(int=10),
                "SC-H08",
                "H08",
                policy.model_dump(),
                facts,
                datetime(2026, 1, 1, tzinfo=UTC) + timedelta(seconds=seconds),
                None,
                50,
            )
            for index, facts in enumerate(
                [
                    {"reporting_channel": True, "verified_response": True},
                    {"reporting_channel": False, "verified_response": False},
                    {"reporting_channel": False},
                ]
            )
        ]
        labels = dict(
            zip(
                (case.id for case in cases),
                (
                    Status.COMPLIANT,
                    Status.NON_COMPLIANT,
                    Status.UNKNOWN,
                ),
                strict=True,
            )
        )
        monkeypatch.setattr(benchmark, "load_inputs", lambda *_: cases)
        monkeypatch.setattr(benchmark, "independent_labels", lambda _: labels)
        return benchmark.run_benchmark("mock", "test", 1, 3, "unused", benchmark.METHODS)

    return create


def test_recomputes_all_methods_from_predictions_not_saved_totals(make_run):
    directory = make_run()
    report = audit_run(directory)
    assert report["passed"] and report["full_case_coverage"]
    assert set(report["methods"]) == set(benchmark.METHODS)
    assert report["cases"] == 3 and report["tenants"] == 1
    assert report["methods"]["M1"]["matches"] == 3
    assert report["methods"]["M1"]["metrics"]["missing_evidence"] == {
        "correct": 1,
        "reference_missing": 1,
        "false": 0,
        "reference_sufficient": 2,
        "excluded_predicted_missing": 0,
    }
    metrics = json.loads((directory / "metrics.json").read_bytes())
    metrics["M1"]["exact_matches"] = 0
    (directory / "metrics.json").write_text(json.dumps(metrics), encoding="utf8")
    with pytest.raises(ValueError, match="Exact matches differ"):
        audit_run(directory)


def test_modified_frozen_input_is_rejected(make_run):
    directory = make_run()
    with (directory / "snapshot.json").open("ab") as stream:
        stream.write(b" ")
    with pytest.raises(ValueError, match="Input hash mismatch"):
        audit_run(directory)


def test_duplicate_prediction_is_rejected(make_run):
    directory = make_run()
    path = directory / "predictions.jsonl"
    first = path.read_text(encoding="utf8").splitlines()[0]
    with path.open("a", encoding="utf8") as stream:
        stream.write(first + "\n")
    with pytest.raises(ValueError, match="Duplicate prediction"):
        audit_run(directory)


def test_paired_runs_require_the_same_snapshot(make_run):
    locked, before, after = make_run(), make_run(), make_run(seconds=1)
    with pytest.raises(ValueError, match="Paired inputs differ: snapshot_sha256"):
        audit_paired(locked, before, after)


def test_unavailable_artifact_is_explicitly_blocked_not_a_fabricated_pass(monkeypatch, tmp_path):
    output = tmp_path / "audit.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "audit_benchmark_artifacts.py",
            "--original",
            str(tmp_path / "missing"),
            "--output",
            str(output),
        ],
    )
    assert main() == 1
    report = json.loads(output.read_bytes())
    assert not report["passed"] and report["status"] == "BLOCKED_OR_INVALID_ARTIFACT"
    assert report["expert_labels_added"] == 0 and report["expert_agreement"] is None
    assert report["expert_intake_checked"] is False
    assert report["ac13_official_status"] == "NOT_ASSIGNED_BY_ARTIFACT_AUDIT"
