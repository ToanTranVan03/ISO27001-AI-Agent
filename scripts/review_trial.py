"""Balanced synthetic dependencies with a deterministic scheduling comparator."""

import argparse
from itertools import permutations
from pathlib import Path

from scripts import multitool_trial as trial


def prepare_trial(output):
    manifest = trial.freeze(output, 26122026)
    tools = trial.react.TOOLS
    selected = []
    for i, (first, second) in zip((10, 11, 15, 12, 13, 16), permutations(tools, 2), strict=True):
        case = manifest["cases"][i]
        assert {trial.react.source_tool(s) for s in case["sources"]} == set(tools)
        case.update(
            tool_order=list(tools),
            dependency=[first, second],
            guidance=f"Nguồn {second} chỉ khả dụng sau khi đọc {first}. "
            "Cần đủ cả ba nguồn trong ba lần đọc.",
        )
        selected.append(case)
    # Diagnostic, excluded from comparative metrics.
    demo = manifest["cases"][14]
    demo.update(checkpoint=2, guidance="")
    manifest.update(
        protocol="balanced-dependencies-v1",
        cases=selected + [demo],
        methods=[
            "FIXED_READERS_VERIFY",
            "DEPENDENCY_RULE_VERIFY",
            "REACT_RECOLLECT_VERIFY",
            "REACT_PREREQUISITES_VERIFY",
        ],
        diagnostic_id=demo["case_id"],
    )
    demo["dependency"] = [tools[0], tools[1]]
    demo["guidance"] = selected[0]["guidance"]
    digest = trial.save(output / "locked.json", manifest)
    (output / "locked.sha256").write_text(digest, encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    if not (folder / "locked.json").exists():
        prepare_trial(folder)
    trial.run(folder, repeats=3)
    from scripts.review_summary import summarize

    trial.save(folder / "review.json", summarize(folder))
