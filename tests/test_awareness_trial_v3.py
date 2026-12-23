import json
from hashlib import sha256

import pytest

from agent_core.training_sources import evaluate
from scripts.awareness_trial_v3 import CASES, create, read, write_rows
from scripts.training_source_fixtures import AID
from tests.test_training_awareness import load


@pytest.mark.parametrize("case,expected", CASES.items())
def test_new_awareness_cases_keep_training_and_results_separate(tmp_path, case, expected):
    folder = tmp_path / "inputs"
    create("A.6.3", AID, folder, case)
    result = evaluate(load(folder), AID)
    assert result["conclusion"] == expected
    assert len(result["criteria"]) == 2 and result["total_subjects"] == 50
    assert result["professional_confirmation"] is False
    if case == "below_threshold":
        assert result["subjects"][0]["criterion_results"][0]["conclusion"] == "Compliant"
        assert result["subjects"][0]["criterion_results"][1]["conclusion"] == "Non-Compliant"
        assert "/awareness_minimum_score" in result["policy_reference"]["json_pointers"]


@pytest.mark.parametrize("score", ["", "nan", "101", "-1"])
def test_invalid_or_missing_awareness_score_never_inherits_compliant(tmp_path, score):
    folder = tmp_path / "inputs"
    create("A.6.3", AID, folder)
    path = folder / "quiz-responses.csv"
    rows = read(path)
    rows[0]["awareness_score"] = score
    write_rows(path, rows)
    registry_path = folder / "quiz-register.json"
    registry = json.loads(registry_path.read_text())
    registry["sources"]["responses"] = sha256(path.read_bytes()).hexdigest()
    registry_path.write_text(json.dumps(registry))
    result = evaluate(load(folder), AID)
    assert result["subjects"][0]["criterion_results"][1]["conclusion"] == "Insufficient Evidence"


def test_attended_is_not_course_completion(tmp_path):
    folder = tmp_path / "inputs"
    create("A.6.3", AID, folder)
    path = folder / "details.csv"
    rows = read(path)
    rows[0]["status"] = "attended"
    write_rows(path, rows)
    result = evaluate(load(folder), AID)
    assert result["subjects"][0]["criterion_results"][0]["conclusion"] == "Insufficient Evidence"
    assert result["subjects"][0]["criterion_results"][1]["conclusion"] == "Compliant"
