"""Freeze a small new acquisition test before model inference; design labels only."""

import argparse
import json
import random
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from scripts.check_control_record_matrix import packet, profiles, violate


def prepare(output: Path):
    output.mkdir(parents=True, exist_ok=False)
    rows = []
    names = (
        "shifted_bucket",
        "initial_complete",
        "scope_interleaved",
        "conflict_reordered",
        "expired",
        "other_target",
        "truly_missing",
        "duplicate_order",
    )
    for i, name in enumerate(names):
        cid = ("A.6.3", "A.7.2", "A.8.8", "A.8.13", "A.8.19")[i % 5]
        good = packet(cid)
        good["target_id"] = f"heldout-target-{i + 101}"
        good["policy_scope"]["target_id"] = good["target_id"]
        bad = deepcopy(good)
        violate(bad, profiles()[cid]["checks"][0])
        items = [good]
        expected = "Compliant"
        if name == "scope_interleaved":
            other = deepcopy(good)
            other["assessment_id"] = "outside-authorized-campaign"
            items = [other, good]
            expected = "Insufficient Evidence"
        elif name == "conflict_reordered":
            items = [bad, good]
            expected = "Insufficient Evidence"
        elif name == "expired":
            good["valid_until"] = "2026-12-01T00:00:00+00:00"
            expected = "Insufficient Evidence"
        elif name == "other_target":
            good["policy_scope"]["target_id"] = "another-target"
            expected = "Insufficient Evidence"
        elif name == "truly_missing":
            good["facts"].clear()
            expected = "Insufficient Evidence"
        elif name == "duplicate_order":
            items = [good, deepcopy(good)]
        random.Random(4729 + i).shuffle(items)
        sources = [
            dict(
                evidence_id=f"holdout-{i + 101}-{j}",
                evidence_type=("EVID_PROBE" if (i + j) % 2 == 0 else "EVID_CONFIGURATION"),
                content=json.dumps(p),
            )
            for j, p in enumerate(items)
        ]
        rows.append(
            dict(
                case_id=f"N{i + 101}",
                control_id=cid,
                sources=sources,
                expected=expected,
                initial_sources=deepcopy(sources) if name == "initial_complete" else [],
                design=name,
            )
        )
    raw = json.dumps(rows, ensure_ascii=False, sort_keys=True).encode()
    (output / "locked-cases.json").write_bytes(raw)
    (output / "locked-cases.sha256").write_text(sha256(raw).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    prepare(parser.parse_args().output)
