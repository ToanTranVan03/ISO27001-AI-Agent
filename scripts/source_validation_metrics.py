"""Metrics over frozen design labels; undefined denominators remain null."""

import argparse
import json
from pathlib import Path


def metrics(rows):
    states = sorted(
        {
            "Compliant",
            "Non-Compliant",
            "Partially Compliant",
            "Insufficient Evidence",
            "Not Applicable",
        }
        | {r[k] for r in rows for k in ("expected", "actual")}
    )
    result = {}
    for state in states:
        tp = sum(r["expected"] == r["actual"] == state for r in rows)
        fp = sum(r["actual"] == state != r["expected"] for r in rows)
        fn = sum(r["expected"] == state != r["actual"] for r in rows)
        tn = sum(r["expected"] != state and r["actual"] != state for r in rows)
        result[state] = dict(
            tp=tp,
            fp=fp,
            fn=fn,
            tn=tn,
            false_positive_rate=fp / (fp + tn) if fp + tn else None,
            precision=tp / (tp + fp) if tp + fp else None,
            recall=tp / (tp + fn) if tp + fn else None,
            f1=2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
        )
    return dict(
        total=len(rows),
        matched=sum(r["expected"] == r["actual"] for r in rows),
        agreement=sum(r["expected"] == r["actual"] for r in rows) / len(rows) if rows else None,
        per_state=result,
        false_compliant=sum(r["actual"] == "Compliant" != r["expected"] for r in rows),
        false_noncompliant=sum(r["actual"] == "Non-Compliant" != r["expected"] for r in rows),
        mapping_coverage=sum(r.get("mapped", False) for r in rows),
        disagreements=[r for r in rows if r["expected"] != r["actual"]],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("proof")
    p.add_argument("--output", required=True)
    a = p.parse_args()
    rows = json.loads(Path(a.proof).read_text(encoding="utf-8"))["results"]
    data = dict(
        reference="Frozen synthetic design labels, not experts; record scope only",
        overall=metrics(rows),
        groups={
            g: metrics([r for r in rows if r["control_id"].startswith(g + ".")])
            for g in ["A.6", "A.7", "A.8"]
        },
    )
    Path(a.output).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(data["overall"], ensure_ascii=True))
