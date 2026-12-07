from datetime import UTC, datetime
from json import loads
from uuid import UUID

import pytest

from compliance_ai import benchmark
from compliance_ai.benchmark import BenchCase, score_predictions
from compliance_ai.provider import Predictions, ReadSelections
from compliance_ai.rules import Status


def test_metrics_keep_abstentions_and_exclusions() -> None:
    measured = score_predictions(
        [
            (Status.NON_COMPLIANT, Status.NON_COMPLIANT),
            (Status.NON_COMPLIANT, Status.UNKNOWN),
            (Status.COMPLIANT, Status.COMPLIANT),
            (Status.COMPLIANT, Status.PARTIAL),
            (Status.UNKNOWN, Status.UNKNOWN),
            (Status.NA, Status.NON_COMPLIANT),
        ]
    )
    assert measured["precision"] == measured["recall"] == measured["f1"] == 0.5
    assert measured["fpr"] == 0.5
    assert measured["coverage"] == 0.6
    assert score_predictions([])["precision"] is None


def test_each_method_uses_own_model_response_and_only_returned_source_ids(
    monkeypatch: pytest.MonkeyPatch, tmp_path,
) -> None:
    catalog = benchmark.research_catalog()
    policy = next(item for item in catalog.policies if item.id == "abc")
    case = BenchCase(
        UUID(int=1), UUID(int=2), "synthetic", "H03", policy.model_dump(),
        {"training_completion_age_days": 20, "training_score": 90},
        datetime(2026, 1, 1, tzinfo=UTC), None, 50,
    )
    monkeypatch.setenv("COMPLIANCE_BENCHMARK_OUTPUT", str(tmp_path))
    monkeypatch.setattr(benchmark, "load_inputs", lambda *_: [case])
    events: list[str] = []

    def pick(_model, requests):
        assert "sources" not in requests[0]
        events.append("choose")
        tool = "none" if len(events) == 2 else "read_case_evidence"
        return ReadSelections.model_validate({"selections": [{"index": 0, "tool": tool}]}), {}

    def classify(_model, inputs):
        events.append("classify")
        sources = inputs[0]["sources"]
        assert ("expected_status" not in inputs[0])
        if len(events) == 3:
            assert sources == []
            status, ids = Status.UNKNOWN, []
        else:
            assert len(sources) == 2
            status = Status.COMPLIANT
            ids = [row["id"] for row in sources] if len(events) == 1 else ["other-case-id"]
        return Predictions.model_validate({
            "predictions": [{"index": 0, "status": status, "evidence_ids": ids}],
        }), {}

    def labels(_ids):
        assert events == ["classify", "choose", "classify", "choose", "classify"]
        return {case.id: Status.COMPLIANT}

    monkeypatch.setattr(benchmark, "ollama_select_reads", pick)
    monkeypatch.setattr(benchmark, "ollama_predict", classify)
    monkeypatch.setattr(benchmark, "independent_labels", labels)
    out = benchmark.run_benchmark("llm", "test", 1, 1, "fixture", benchmark.METHODS)
    rows = [loads(line) for line in (out / "predictions.jsonl").read_text().splitlines()]
    assert [row["prediction"] for row in rows] == [
        Status.COMPLIANT, Status.COMPLIANT, Status.UNKNOWN, Status.UNKNOWN,
    ]
    assert rows[-1]["gate"] == "unsupported_citations" and rows[-1]["evidence_ids"] == []
    tools = [loads(line) for line in (out / "tools.jsonl").read_text().splitlines()]
    assert [(row["method"], row["execution"]) for row in tools] == [
        ("M3", "no_read_selected"), ("M4", "read_completed"),
    ]
