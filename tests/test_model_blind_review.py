"""Model-only review validation; these synthetic tests are not expert judgments."""

import copy
import hashlib
import json
from pathlib import Path

import pytest

from scripts.audit_model_blind_review import check_freeze, pointer, validate_a88, validate_ac06

CASES = [{"case_id": "X01", "answer": "Tôi báo SOC."}]
ROW = {
    "case_id": "X01",
    "criterion": "report",
    "label": "present",
    "citation": "X01.answer: báo SOC",
    "rationale": "Nêu đầu mối báo cáo.",
}


def test_ac06_valid_and_missing_rows_are_separate():
    valid, issues = validate_ac06([ROW], CASES, ["report", "safe_response"])
    assert len(valid) == 1
    assert issues == [{"key": ("X01", "safe_response"), "errors": ["missing row"]}]


def test_duplicate_labels_cannot_increase_coverage():
    valid, issues = validate_ac06([ROW, ROW], CASES, ["report"])
    assert valid == [] and len(issues) == 2


@pytest.mark.parametrize(
    "field,value",
    [
        ("label", "PASS"),
        ("case_id", "unknown"),
        ("citation", "X01.answer: tôi chưa nói câu này"),
        ("rationale", ""),
    ],
)
def test_ac06_rejects_invalid_label_unknown_case_or_nonliteral_citation(field, value):
    row = dict(ROW, **{field: value})
    assert not validate_ac06([row], CASES, ["report"])[0]


def test_a88_exact_json_field_value_and_no_false_agreement():
    sources = {"source.json": {"scope": "container only", "periodic": False}}
    row = {
        "criterion": "scan",
        "conclusion": "Insufficient Evidence",
        "rationale": "Thiếu kỳ.",
        "citations": [{"file": "source.json", "field": "/periodic", "value": "false"}],
    }
    assert validate_a88([row], sources, ["scan"])[1] == []
    wrong = copy.deepcopy(row)
    wrong["citations"][0]["value"] = "true"
    assert validate_a88([wrong], sources, ["scan"])[0] == []
    wrong["citations"][0]["field"] = "/missing"
    assert validate_a88([wrong], sources, ["scan"])[0] == []


def test_json_pointer_escape_and_array():
    assert pointer({"a/b": [{"x~y": 7}]}, "/a~1b/0/x~0y") == 7
    with pytest.raises(ValueError):
        pointer({}, "$.not_a_pointer")


def frozen_fixture(folder):
    """Synthetic transcript only; no model is invoked by this fixture."""
    outside = str(Path(__file__).resolve().parents[2])
    command = [
        "codex",
        "exec",
        "-C",
        outside,
        "--model",
        "gpt-6.2-astra",
        "--ephemeral",
        "--ignore-user-config",
        "project_doc_max_bytes=0",
    ]
    for feature in ("shell_tool", "unified_exec", "apps", "memories"):
        command += ["--disable", feature]
    grade = {"rows": []}
    events = [
        {"type": "thread.started", "thread_id": "synthetic-thread"},
        {"type": "item.completed", "item": {"type": "agent_message", "text": json.dumps(grade)}},
        {"type": "turn.completed"},
    ]
    files = {
        "ac06-first.json": json.dumps(grade),
        "ac06-command.json": json.dumps(command),
        "ac06-events.jsonl": "\n".join(json.dumps(e) for e in events),
    }
    for file, text in files.items():
        (folder / file).write_text(text, encoding="utf-8")
    freeze = {
        "thread_id": "synthetic-thread",
        "review_type": "MODEL_TECHNICAL_ONLY",
        "human_expert_labels": 0,
        "sha256": {n: hashlib.sha256((folder / n).read_bytes()).hexdigest() for n in files},
    }
    (folder / "ac06-freeze.json").write_text(json.dumps(freeze), encoding="utf-8")
    return freeze


def test_frozen_response_cannot_be_changed_after_comparison(tmp_path):
    frozen_fixture(tmp_path)
    assert check_freeze(tmp_path, "ac06")["human_expert_labels"] == 0
    (tmp_path / "ac06-first.json").write_text('{"rows":[1]}', encoding="utf-8")
    with pytest.raises(ValueError, match="Frozen artifact changed"):
        check_freeze(tmp_path, "ac06")


@pytest.mark.parametrize("item_type", ["command_execution", "mcp_tool_call", "web_search"])
def test_even_frozen_tool_use_invalidates_blind_review(tmp_path, item_type):
    freeze = frozen_fixture(tmp_path)
    path = tmp_path / "ac06-events.jsonl"
    with path.open("a", encoding="utf-8") as stream:
        stream.write("\n" + json.dumps({"type": "item.completed", "item": {"type": item_type}}))
    freeze["sha256"][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    (tmp_path / "ac06-freeze.json").write_text(json.dumps(freeze), encoding="utf-8")
    with pytest.raises(ValueError, match="used tools"):
        check_freeze(tmp_path, "ac06")


def test_public_model_results_remain_separate_from_human_experts():
    data = json.loads(Path("docs/defense/second-model-blind-review-1211.json").read_bytes())
    assert data["human_expert_labels"] == {"ac06": 0, "a88": 0}
    assert data["expert_agreement"] is None and data["checklist_pass"] == 11
    assert data["superiority_over_qwen"] == "NOT_ESTABLISHED"
    assert data["model_sessions"]["ac06"]["thread_id"] != data["model_sessions"]["a88"]["thread_id"]
    assert data["ac06"]["valid"] == 27 and data["a88"]["valid"] == 2
    assert data["ac06"]["qwen_uncited"] == 8
