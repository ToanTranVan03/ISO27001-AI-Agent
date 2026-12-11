"""5-minute defense rehearsal stopwatch & offline `docs/defense/` SHA-256 verifier.

Supports:
- Interactive real-time stopwatch mode (default) for actual spoken rehearsal.
- `--non-interactive --simulate` mode for automated testing without blocking on `input()`.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
import time
from datetime import UTC, datetime
from html.parser import HTMLParser
from io import TextIOWrapper
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFENSE_DIR = ROOT / "docs" / "defense"
OFFLINE_PAGES: tuple[str, ...] = (
    "start.html",
    "a88-react-archive.html",
    "a819-catalog-archive.html",
    "ac06-c06-archive.html",
    "a813-restore-archive.html",
)
BUDGET_SECONDS = 300.0

SEGMENTS: tuple[dict[str, Any], ...] = (
    {
        "id": "S1",
        "title": "Mở bài, phạm vi 56 control & nguyên tắc liêm chính",
        "target_seconds": 35.0,
        "page": "start.html",
    },
    {
        "id": "S2",
        "title": "Luồng AI Agent ReAct (Ollama), chế độ thực thi & chống Prompt Injection",
        "target_seconds": 60.0,
        "page": "a88-react-archive.html",
    },
    {
        "id": "S3",
        "title": "Kiểm chứng VERIFY trên A.8.19 (T01/T02) và A.8.13 (khôi phục)",
        "target_seconds": 60.0,
        "page": "a819-catalog-archive.html",
    },
    {
        "id": "S4",
        "title": "Khắc phục khép kín A.8.8 (zlib1g), tách vai trò & biên nhận trước-sau",
        "target_seconds": 60.0,
        "page": "a88-criterion-archive.html",
    },
    {
        "id": "S5",
        "title": "Đánh giá con người AC06 (C06), đối chứng M1-M4 & preflight AC11",
        "target_seconds": 45.0,
        "page": "ac06-c06-archive.html",
    },
    {
        "id": "S6",
        "title": "Tổng kết 11/15 PASS, giới hạn minh bạch (AC03/AC06/AC11/AC13) & Q&A",
        "target_seconds": 40.0,
        "page": "start.html",
    },
)


class _ArchiveExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._active = False
        self.payload = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "script" and dict(attrs).get("id") == "archived-files":
            self._active = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self._active = False

    def handle_data(self, data: str) -> None:
        if self._active:
            self.payload += data


def verify_defense_archives(folder: Path = DEFENSE_DIR) -> dict[str, Any]:
    """Verify file SHA-256 and embedded base64 payload SHA-256 across all 5 offline pages."""
    pages: list[dict[str, Any]] = []
    errors: list[str] = []
    for name in OFFLINE_PAGES:
        path = folder / name
        if not path.is_file():
            errors.append(f"Thiếu trang ngoại tuyến: {name}")
            continue
        raw = path.read_bytes()
        page_sha = hashlib.sha256(raw).hexdigest()
        parser = _ArchiveExtractor()
        parser.feed(raw.decode("utf-8"))
        embedded_count = 0
        if parser.payload.strip():
            try:
                archived = json.loads(parser.payload)
                for embedded_name, item in archived.items():
                    decoded = base64.b64decode(item["base64"], validate=True)
                    actual_sha = hashlib.sha256(decoded).hexdigest()
                    if actual_sha != item["sha256"]:
                        errors.append(f"{name}/{embedded_name}: sai SHA-256 nội dung nhúng.")
                    embedded_count += 1
            except Exception as exc:
                errors.append(f"{name}: lỗi đọc khối archived-files ({exc}).")
        pages.append(
            {
                "file": name,
                "bytes": len(raw),
                "sha256": page_sha,
                "embedded_artifacts_verified": embedded_count,
            }
        )
    return {
        "defense_dir": str(folder),
        "pages_checked": len(pages),
        "passed": len(pages) == len(OFFLINE_PAGES) and not errors,
        "errors": errors,
        "pages": pages,
    }


def run_rehearsal(
    *,
    speaker: str,
    simulate: bool,
    segment_seconds: list[float] | None = None,
    folder: Path = DEFENSE_DIR,
) -> dict[str, Any]:
    archive_check = verify_defense_archives(folder)
    if not archive_check["passed"]:
        raise ValueError(f"Kiểm tra trang ngoại tuyến thất bại: {archive_check['errors']}")

    if simulate:
        durations = (
            segment_seconds
            if segment_seconds is not None
            else [float(seg["target_seconds"]) for seg in SEGMENTS]
        )
        if len(durations) != len(SEGMENTS):
            raise ValueError(f"Cần đúng {len(SEGMENTS)} giá trị thời lượng cho 6 chặng.")
        if any(val <= 0 for val in durations):
            raise ValueError("Thời lượng từng chặng phải lớn hơn 0 giây.")
    else:
        durations = []
        print("=== DIỄN TẬP BẢO VỆ 5 PHÚT (300s) ===")
        input("Nhấn Enter để bắt đầu bấm giờ Chặng 1...")
        for idx, seg in enumerate(SEGMENTS, start=1):
            t0 = time.monotonic()
            print(
                f"[{seg['id']}] {seg['title']} "
                f"(mục tiêu {seg['target_seconds']:.0f}s · mở {seg['page']})"
            )
            prompt = (
                f"Nhấn Enter khi kết thúc Chặng {idx}/{len(SEGMENTS)}..."
                if idx < len(SEGMENTS)
                else "Nhấn Enter khi kết thúc toàn bộ bài bảo vệ..."
            )
            input(prompt)
            durations.append(round(time.monotonic() - t0, 3))

    records: list[dict[str, Any]] = []
    cumulative = 0.0
    for seg, actual in zip(SEGMENTS, durations, strict=True):
        cumulative = round(cumulative + actual, 3)
        delta = round(actual - float(seg["target_seconds"]), 3)
        records.append(
            {
                "id": seg["id"],
                "title": seg["title"],
                "page": seg["page"],
                "target_seconds": float(seg["target_seconds"]),
                "actual_seconds": round(actual, 3),
                "delta_seconds": delta,
                "cumulative_seconds": cumulative,
            }
        )

    total_seconds = round(sum(durations), 3)
    overtime = round(max(0.0, total_seconds - BUDGET_SECONDS), 3)
    report: dict[str, Any] = {
        "protocol": "defense-rehearsal-5min-v1",
        "recorded_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
        "speaker": speaker,
        "is_simulated_timing": simulate,
        "budget_seconds": BUDGET_SECONDS,
        "total_seconds": total_seconds,
        "within_5min_budget": total_seconds <= BUDGET_SECONDS,
        "overtime_seconds": overtime,
        "archives_verified": archive_check,
        "segments": records,
        "note": (
            "Thời lượng mô phỏng dùng kiểm thử công cụ; không dùng thay thời lượng diễn tập thật."
            if simulate
            else "Thời lượng bấm giờ thực tế trong phiên diễn tập cục bộ."
        ),
    }
    canonical = json.dumps(report, ensure_ascii=False, sort_keys=True).encode("utf-8")
    report["report_sha256"] = hashlib.sha256(canonical).hexdigest()
    return report


def main() -> int:
    if isinstance(sys.stdout, TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--speaker", default="Presenter", help="Tên người diễn tập.")
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Không chờ Enter trên bàn phím (kết hợp --simulate cho kiểm thử tự động).",
    )
    parser.add_argument(
        "--simulate",
        action="store_true",
        help="Chạy chế độ mô phỏng thời lượng cho kiểm thử tự động.",
    )
    parser.add_argument(
        "--segment-seconds",
        default="",
        help="Danh sách 6 thời lượng giây cách nhau bởi dấu phẩy khi dùng --simulate.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Đường dẫn tệp JSON xuất biên bản thời lượng (tùy chọn).",
    )
    args = parser.parse_args()

    simulate = bool(args.simulate or args.non_interactive)
    custom_seconds: list[float] | None = None
    if args.segment_seconds.strip():
        custom_seconds = [float(x.strip()) for x in args.segment_seconds.split(",")]

    report = run_rehearsal(
        speaker=args.speaker,
        simulate=simulate,
        segment_seconds=custom_seconds,
    )
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if report["archives_verified"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
