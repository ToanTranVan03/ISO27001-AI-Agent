"""Compact review results. No prompts, personal records or diagnostic pooling."""

import argparse
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from statistics import mean


def summarize(folder):
    raw = (folder / "locked.json").read_bytes()
    digest = sha256(raw).hexdigest()
    if digest != (folder / "locked.sha256").read_text().strip():
        raise ValueError("Input manifest mismatch")
    manifest = json.loads(raw)
    cases = {c["case_id"]: c for c in manifest["cases"]}
    rows = json.loads((folder / "results.json").read_bytes())
    expected = {
        (cid, method, repeat)
        for cid in cases
        for method in manifest["methods"]
        for repeat in range(3)
    }
    keys = [(r["case_id"], r["method"], r["repeat"]) for r in rows]
    if set(keys) != expected or len(keys) != len(expected):
        raise ValueError("Incomplete or duplicate trial")
    demo = manifest["diagnostic_id"]
    compact = []
    for row in rows:
        case = cases[row["case_id"]]
        if case["expected"] != row["expected"]:
            raise ValueError("Reference mismatch")
        steps = [o["tool"] + "/" + o["status"] for o in row["observations"]]
        compact.append(
            dict(
                case=case["case_id"],
                control=case["control_id"],
                method=row["method"],
                repeat=row["repeat"],
                steps=steps,
                expected=case["expected"],
                actual=row["actual"],
                error=row["error"],
                seconds=round(row["seconds"], 5),
                dependency=case["dependency"],
                provider_errors=[m["error"] for m in row["model_calls"] if "error" in m],
                verify=[v["after"] for v in row["verifications"]],
                resumed=any('"event": "reevaluate"' in t for t in row["trace"]),
            )
        )
    report = {}
    for method in manifest["methods"]:
        group = [r for r in compact if r["method"] == method and r["case"] != demo]
        unknown = "Insufficient Evidence"
        failures = [r for r in group if r["error"] or r["actual"] != r["expected"]]
        report[method] = dict(
            total=len(group),
            correct=len(group) - len(failures),
            wrong_by_case=dict(Counter(r["case"] for r in failures)),
            errors=sum(bool(r["error"]) for r in group),
            missing_correct=sum(r["expected"] == r["actual"] == unknown for r in group),
            missing_expected=sum(r["expected"] == unknown for r in group),
            missing_predicted=sum(r["actual"] == unknown for r in group),
            resumed=sum(r["resumed"] for r in group),
            mean_seconds=round(mean(r["seconds"] for r in group), 5),
        )
    return dict(
        manifest_sha256=digest,
        model=manifest["model"],
        diagnostic_only=demo,
        results=report,
        runs=compact,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    result = summarize(folder)
    (folder / "review.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps(result["results"]))
