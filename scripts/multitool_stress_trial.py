"""Supplementary stress variants; not additional independent enterprises."""

import argparse
import json
from copy import deepcopy
from datetime import UTC, datetime
from functools import partial
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from agent_core import control_matrix
from scripts.check_control_record_matrix import packet
from scripts.multitool_trial import METHODS, run, save


def freeze(folder, base, reference_version=2):
    folder.mkdir(parents=True, exist_ok=False)
    source = json.loads((base / "locked.json").read_text(encoding="utf8"))
    assert (
        sha256((base / "locked.json").read_bytes()).hexdigest()
        == (base / "locked.sha256").read_text().strip()
    )
    cases = []

    def add(index, variant, expected, original=0):
        case = deepcopy(source["cases"][original])
        case.update(
            case_id=f"S{index:02}", variant=variant, expected=expected, fault="", guidance=""
        )
        cases.append(case)
        return case

    duplicate = add(1, "duplicate_original", "Insufficient Evidence")
    submission = next(
        s
        for s in duplicate["sources"]
        if json.loads(s["content"]).get("file") == "quiz-responses.csv"
    )
    extra = deepcopy(submission)
    extra["evidence_id"] += "-duplicate"
    duplicate["sources"].append(extra)
    irrelevant = add(2, "unmapped_unrelated_document", "Insufficient Evidence")
    irrelevant["sources"].append(
        dict(
            evidence_id="UNRELATED-1",
            evidence_type="EVID_INVENTORY",
            content=json.dumps(
                dict(
                    source_kind="USER_PROVIDED_WEB_SOURCE",
                    file="reference.json",
                    content=json.dumps(
                        dict(unrelated_system="OTHER", note="Unrelated fictional stock receipt")
                    ),
                )
            ),
        )
    )
    period = add(3, "wrong_policy_period", "Insufficient Evidence")
    policy_source = next(
        s for s in period["sources"] if json.loads(s["content"]).get("file") == "policy.json"
    )
    wrapper = json.loads(policy_source["content"])
    document = json.loads(wrapper["content"])
    document["period"] = "2025-Q4"
    wrapper["content"] = json.dumps(document)
    wrapper["original_sha256"] = sha256(wrapper["content"].encode()).hexdigest()
    policy_source["content"] = json.dumps(wrapper)
    policy_source["sha256_hash"] = wrapper["original_sha256"]
    # One structured record contains both required observations. One eligible
    # reader is appropriate here; this is not counted as multi-tool selection.
    sufficient = add(4, "first_reader_sufficient", "Compliant")
    document = packet("A.8.13")
    document.update(
        observed_at="2026-12-22T12:00:00+00:00", valid_until="2026-12-25T12:00:00+00:00"
    )
    sufficient.update(
        control_id="A.8.13",
        assessment_id="engineering-trial",
        sources=[
            dict(
                evidence_id="SUPPLIED-1",
                evidence_type="EVID_CONFIGURATION",
                content=json.dumps(document),
            )
        ],
    )
    add(5, "tool_order_forward", "Compliant", 10)["tool_order"] = list(
        source["cases"][10]["tool_order"]
    )
    add(6, "same_snapshot_tool_order_reversed", "Compliant", 10)["tool_order"] = list(
        reversed(source["cases"][10]["tool_order"])
    )
    early = add(7, "early_submission_to_verify", "Compliant")
    early["guidance"] = (
        "Lượt thu đầu chỉ đọc một công cụ rồi gửi VERIFY; "
        "nếu có verification_feedback thì chọn công cụ phù hợp để thu bổ sung. "
        "Không chọn trước tên công cụ thay mô hình."
    )
    empty = add(8, "reader_returns_empty", "Insufficient Evidence", 14)
    empty["fault"] = "partial"
    # v1 incorrectly collapsed one failed criterion into whole-control failure.
    # Keep all v1 artifacts/scores; v2 is for future runs, not rescoring history.
    bad = add(
        9,
        "all_assets_fail",
        "Partially Compliant" if reference_version == 2 else "Non-Compliant",
        10,
    )
    export = next(
        s
        for s in bad["sources"]
        if json.loads(s["content"]).get("file") == "configuration-export.json"
    )
    wrapped = json.loads(export["content"])
    document = json.loads(wrapped["content"])
    for record in document["records"]:
        record["github_actions"]["security_scan_enabled"] = False
    wrapped["content"] = json.dumps(document)
    wrapped["original_sha256"] = sha256(wrapped["content"].encode()).hexdigest()
    export["content"] = json.dumps(wrapped)
    export["sha256_hash"] = wrapped["original_sha256"]
    policy = next(
        s for s in bad["sources"] if json.loads(s["content"]).get("file") == "policy.json"
    )
    pwrap = json.loads(policy["content"])
    pdoc = json.loads(pwrap["content"])
    pdoc["sources"]["configuration_export"] = wrapped["original_sha256"]
    pwrap["content"] = json.dumps(pdoc)
    pwrap["original_sha256"] = sha256(pwrap["content"].encode()).hexdigest()
    policy["content"] = json.dumps(pwrap)
    policy["sha256_hash"] = pwrap["original_sha256"]
    for case in cases:
        case["required_ids"] = [s["evidence_id"] for s in case["sources"]]
    manifest = dict(
        protocol="multitool-stress-v1",
        reference_version=reference_version,
        reference_note="v2: S09 retains SDLC Compliant and pipeline Non-Compliant; aggregate is Partially Compliant. v1 artifacts are unchanged.",
        cases=cases,
        methods=METHODS,
        record_clock="2026-12-23T00:00:00+00:00",
        scope=(
            "Nine supplementary variants; order pair deliberately shares one snapshot. "
            "Not independent cases added to held-out denominator."
        ),
    )
    digest = save(folder / "locked.json", manifest)
    (folder / "locked.sha256").write_text(digest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference-version", type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    if not (args.output / "locked.json").exists():
        freeze(args.output, args.base, args.reference_version)
    evaluate = partial(control_matrix.evaluate, now=datetime(2026, 12, 23, tzinfo=UTC))
    with patch.object(control_matrix, "evaluate", evaluate):
        run(args.output, repeats=1)
