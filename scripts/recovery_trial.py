"""Test partial A.8.13 reads without forcing a VERIFY checkpoint."""

import json
from hashlib import sha256
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from scripts import multitool_trial as trial


def submissions(path):
    raw = path.read_bytes()
    if len(raw) > 100000:
        raise ValueError("Submission too large")
    rows = json.loads(raw)
    if not isinstance(rows, list) or not 1 <= len(rows) <= 20:
        raise ValueError("Expected 1 to 20 records")
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"copy", "restore", "delivery", "expected"}:
            raise ValueError("Invalid fields")
        if any(
            not isinstance(row[k], str) or not 40 <= len(row[k]) <= 2000
            for k in ("copy", "restore")
        ):
            raise ValueError("Use synthetic text from 40 to 2000 characters")
        if row["delivery"] not in ("late", "absent", "complete") or row["expected"] not in (
            "Compliant",
            "Partially Compliant",
            "Insufficient Evidence",
        ):
            raise ValueError("Invalid delivery or reference")
    return rows, sha256(raw).hexdigest()


def freeze(folder, submission=None):
    folder.mkdir(parents=True, exist_ok=False)
    cases = []
    original = "ABC synthetic archive copy for recovery test 2712"
    changed = "ABC changed recovered document for comparison 2712"
    records = [
        dict(copy=original, restore=text, delivery=delivery, expected=status)
        for text, delivery, status in [
            (original, "late", "Compliant"),
            (changed, "late", "Partially Compliant"),
            (original, "absent", "Insufficient Evidence"),
            (original, "complete", "Compliant"),
        ]
    ]
    submission_hash = None
    if submission:
        records, submission_hash = submissions(submission)
    for i, record in enumerate(records):
        variant, expected = record["delivery"], record["expected"]
        aid = str(uuid5(NAMESPACE_URL, f"recovery-trial/{i}"))
        root = folder / f"R{i}"
        root.mkdir()
        original = record["copy"].encode()
        restored = record["restore"].encode()
        shared = dict(
            assessment_id=aid,
            backup_id="BK-1",
            asset_id="LAB-1",
            object_id="DOC-1",
            is_synthetic=True,
        )
        digest = sha256(original).hexdigest()
        trial.save(
            root / "copy.json",
            dict(
                **shared,
                schema="a813-backup-receipt-v1",
                data_file="copy.txt",
                created_at="2026-12-01T01:00:00Z",
                backup_sha256=digest,
            ),
        )
        trial.save(
            root / "restore.json",
            dict(
                **shared,
                schema="a813-restore-receipt-v1",
                data_file="restore.txt",
                restored_at="2026-12-02T01:00:00Z",
                input_sha256=digest,
                restored_sha256=sha256(restored).hexdigest(),
            ),
        )
        (root / "copy.txt").write_bytes(original)
        (root / "restore.txt").write_bytes(restored)
        sources = trial.sources(root, "A.8.13", aid)
        delayed = next(
            s["evidence_id"] for s in sources if json.loads(s["content"])["file"] == "restore.txt"
        )
        cases.append(
            dict(
                case_id=f"R{i}",
                control_id="A.8.13",
                assessment_id=aid,
                sources=sources,
                expected=expected,
                fault=variant,
                delayed=delayed,
                required_ids=[s["evidence_id"] for s in sources],
                tool_order=list(trial.react.TOOLS),
            )
        )
    digest = trial.save(
        folder / "locked.json",
        dict(
            protocol="partial-reader-v1",
            submission_sha256=submission_hash,
            cases=cases,
            methods=["FIXED_READERS_VERIFY", "RULE_RETRY_VERIFY", "REACT_RECOLLECT_VERIFY"],
            model="qwen2.5:7b",
        ),
    )
    (folder / "locked.sha256").write_text(digest, encoding="ascii")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--submission", type=Path)
    args = parser.parse_args()
    folder = args.output
    freeze(folder, args.submission)
    trial.run(folder, repeats=3)
