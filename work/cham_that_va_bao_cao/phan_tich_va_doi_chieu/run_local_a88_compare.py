"""Local comparison wrapper for the recreated A.8.8 blind ZIP (preserves `main` untouched)."""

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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", type=Path, required=True)
    parser.add_argument("--returned", type=Path, required=True)
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "work/cham_that_va_bao_cao/phan_tich_va_doi_chieu/a88-agent-report-a8cb2edc.json",
    )
    parser.add_argument("--reviewer-confirmed", action="store_true")
    parser.add_argument("--test-data", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    with ZipFile(args.packet) as zf:
        manifest = json.loads(zf.read(a88.MANIFEST).decode("utf-8"))
        rubric_sha = manifest["rubric_sha256"]
        if hashlib.sha256(zf.read(a88.RUBRIC)).hexdigest() != rubric_sha:
            raise ValueError("Hash rubric không khớp manifest trong ZIP.")
        sources = {
            name: a88.verify_source(name, zf.read(name), manifest)
            for name in manifest["sources"]
        }

    run, _anchors = a88.read_run(args.report)
    result = {
        "packet_sha256": manifest["packet_sha256"],
        "zip_sha256": hashlib.sha256(args.packet.read_bytes()).hexdigest(),
        "rubric_sha256": rubric_sha,
        **a88.checked_return(
            run,
            manifest,
            sources,
            args.returned,
            test_data=args.test_data,
            confirmed=args.reviewer_confirmed,
        ),
    }
    if args.output:
        a88.write_comparison_output(args.output, args.packet, args.report, manifest, sources, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result.get("issues") else 0


if __name__ == "__main__":
    raise SystemExit(main())
