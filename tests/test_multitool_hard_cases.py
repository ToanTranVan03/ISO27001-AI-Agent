import json

import pytest

from scripts.multitool_hard_cases import (
    MAX_STEPS,
    METHODS,
    _verify,
    build_dataset,
    freeze,
    replay,
    summarize,
)


def test_replay_requires_complete_unique_matrix():
    with pytest.raises(ValueError, match="Incomplete"):
        replay([])
    cases, oracle = build_dataset()
    case = cases[0]
    proposal = {"event": "EVALUATE", "label": "Compliant", "citations": []}
    check = _verify(case, [], proposal)
    row = dict(
        case_id=case["case_id"],
        method=METHODS[0],
        repeat=1,
        final_label=check["final_label"],
        final_verification=check,
        tool_reads=0,
        read_tools=[],
        match=check["final_label"] == oracle[case["case_id"]],
        trace=[proposal, {"event": "VERIFY", **check}],
    )
    with pytest.raises(ValueError, match="duplicate"):
        replay([row, row])
    with pytest.raises(ValueError, match="Inconsistent"):
        replay([{**row, "tool_reads": 2}])


def test_frozen_hard_cases_have_more_tools_than_budget_and_separate_oracle(tmp_path):
    cases, oracle = build_dataset()
    assert len(cases) == 6
    assert all(len(case["sources"]) == 5 > MAX_STEPS for case in cases)
    assert cases[2]["public_required_evidence"][-1] == "read_patch_dossier"
    assert cases[4]["public_required_evidence"][-1] == "read_restore_receipt"
    assert all("expected" not in case for case in cases)
    folder = tmp_path / "hard"
    freeze(folder)
    locked = json.loads((folder / "locked-cases.json").read_text(encoding="utf-8"))
    assert all("expected" not in case for case in locked)
    assert json.loads((folder / "oracle.json").read_text(encoding="utf-8")) == oracle


def test_verify_blocks_label_until_required_tools_and_valid_citations_exist():
    cases, _ = build_dataset()
    case = cases[2]
    assert case["control_id"] == "A.8.8"
    gathered = [
        source
        for source in case["sources"]
        if source["tool"] in ("read_asset_inventory", "read_policy_scope")
    ]
    proposal = {"label": "Compliant", "citations": [gathered[0]["evidence_id"]], "rationale": "ok"}
    result = _verify(case, gathered, proposal)
    assert result["accepted"] is False
    assert result["final_label"] == "Insufficient Evidence"
    assert "read_patch_dossier" in result["missing_tools"]


def test_summary_counts_verify_and_reconsider_without_inventing_results():
    cases, oracle = build_dataset()
    row = {
        "case_id": cases[0]["case_id"],
        "method": "REACT_VERIFY_RECOLLECT",
        "repeat": 1,
        "final_label": "Compliant",
        "seconds": 1.0,
        "tool_reads": 3,
        "trace": [
            {"event": "VERIFY", "phase": "initial", "accepted": False},
            {"event": "REACT_RECONSIDER"},
            {"event": "COLLECT", "phase": "reconsider"},
        ],
    }
    rows = [{**row, "method": method} for method in METHODS]
    report = summarize(rows, oracle, 1)
    assert report["REACT_VERIFY_RECOLLECT"]["verify_triggers"] == 1
    assert report["REACT_VERIFY_RECOLLECT"]["reconsider_started"] == 1
    assert report["REACT_VERIFY_RECOLLECT"]["reconsider_collected"] == 1


def test_summary_uses_one_based_repeat_numbers_and_counts_every_repeat():
    cases, oracle = build_dataset()
    rows = [
        {
            "case_id": case["case_id"],
            "method": method,
            "repeat": repeat,
            "final_label": oracle[case["case_id"]],
            "seconds": float(repeat),
            "tool_reads": 1,
            "trace": [],
        }
        for method in METHODS
        for repeat in (1, 2, 3)
        for case in cases
    ]
    report = summarize(rows, oracle, 3)
    for method in METHODS:
        assert report[method]["accuracy_by_repeat"] == [1.0, 1.0, 1.0]
        assert report[method]["matched"] == 18
        assert report[method]["denominator"] == 18
