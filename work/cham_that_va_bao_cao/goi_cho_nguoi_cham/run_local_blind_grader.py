"""Local zero-leakage wrapper around `scripts/interactive_blind_grader.py` for recreated ZIPs.

Never modifies tracked files on `main` and never reads any AI results or answer keys.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import prepare_a88_criterion_handoff as a88  # noqa: E402
import receive_ac06  # noqa: E402
from scripts import interactive_blind_grader as grader  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="kind", required=True)
    for kind in ("ac06", "a88"):
        cmd = sub.add_parser(kind)
        cmd.add_argument("--packet", type=Path, required=True)
        cmd.add_argument("--output", type=Path, required=True)
        cmd.add_argument("--reviewer")
    args = parser.parse_args()

    packet = args.packet.resolve()
    zip_sha = hashlib.sha256(packet.read_bytes()).hexdigest()
    if args.kind == "ac06":
        receive_ac06.LOCKED_SHA = zip_sha
    else:
        with ZipFile(packet) as zf:
            manifest = json.loads(zf.read(a88.MANIFEST).decode("utf-8"))
        grader.A88_ZIP_SHA = zip_sha
        grader.A88_PACKET_ID = manifest["packet_sha256"]
        a88.RUBRIC_SHA256 = manifest["rubric_sha256"]

    grader.grade(args.kind, packet, args.output, reviewer=args.reviewer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
