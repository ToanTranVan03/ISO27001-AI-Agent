"""CLI to prepare, inspect, and verify a full 56-control research intake package & SoA flow.

Preserves existing manifests/files by default; never alters formal audit history
or fabricates independent expert labels.
"""

from __future__ import annotations

import argparse
import json
import sys
from io import TextIOWrapper
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evidence_collectors.enterprise_56_pack import (  # noqa: E402
    populate_56_manifests,
    verify_full56_soa_flow,
)


def main() -> int:
    if isinstance(sys.stdout, TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--assessment-id",
        required=True,
        help="UUID đợt đánh giá (khuyến nghị dùng đợt mô phỏng/diễn tập riêng).",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=None,
        help="Thư mục gốc gói hồ sơ (mặc định dùng data/evidence-packages).",
    )
    parser.add_argument(
        "--observed-at",
        default="2026-12-10T09:00:00+07:00",
        help="Mốc thời gian quan sát ISO 8601 có múi giờ.",
    )
    parser.add_argument(
        "--overwrite-existing",
        action="store_true",
        help="Ghi đè cả các manifest đã có nguồn (mặc định bảo toàn nguồn cũ).",
    )
    parser.add_argument(
        "--verify-soa-flow",
        action="store_true",
        help="Chạy kiểm chứng khép kín build_scope + SoA readiness trên 56 control.",
    )
    args = parser.parse_args()
    assessment_id = str(UUID(args.assessment_id))

    if args.verify_soa_flow:
        report = verify_full56_soa_flow(
            assessment_id,
            root=args.output_root,
            observed_at=args.observed_at,
            preserve_existing=not args.overwrite_existing,
        )
    else:
        report = populate_56_manifests(
            assessment_id,
            root=args.output_root,
            observed_at=args.observed_at,
            preserve_existing=not args.overwrite_existing,
        )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    issue_count = (
        report["pack"]["issue_count"] if args.verify_soa_flow else report["issue_count"]
    )
    return 0 if issue_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
