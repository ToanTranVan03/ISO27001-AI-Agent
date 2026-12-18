"""Interactive 5-minute (300s) defense rehearsal timer with SHA-256 timing receipt.

Supports:
- Default interactive mode (`INTERACTIVE_LIVE_TIMER`): uses real wall-clock `time.monotonic()`
  while the presenter walks through the 5 defense segments and presses Enter after each segment.
- `--non-interactive --simulate` (`SIMULATED_DRY_RUN_NOT_LIVE_REHEARSAL`): deterministic
  dry-run mode for automated CI/pytest verification only (explicitly labeled non-live).

Does not touch operational DB (`8001`), demo DB (`8002`), or offline archive manifests.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.verify_defense_archives import verify_defense_archives  # noqa: E402

TOTAL_BUDGET_SECONDS = 300

DEFENSE_SEGMENTS: tuple[dict[str, Any], ...] = (
    {
        "id": "S1_SCOPE_AND_ARCHITECTURE",
        "title": "Mở đầu, phạm vi 56 control & kiến trúc LangGraph/ReAct",
        "budget_seconds": 45,
        "talking_points": [
            (
                "Giới thiệu phạm vi nghiên cứu: 56 control (A.6, A.7, A.8), "
                "lấy bằng chứng nguồn làm gốc (Evidence-First)."
            ),
            (
                "Nêu rõ ranh giới: công cụ hỗ trợ đánh giá tuân thủ, "
                "không thay chứng nhận ISO hay kiểm toán chính thức."
            ),
        ],
        "reference": "docs/defense/start.html",
    },
    {
        "id": "S2_A88_REACT_LIVE_OR_ARCHIVE",
        "title": "Demo AI Agent ReAct (A.8.8) trên cổng 8002 hoặc bản lưu ngoại tuyến",
        "budget_seconds": 75,
        "talking_points": [
            (
                "Mở báo cáo lượt 9fbc6952 (hoặc trang a88-react-archive.html): "
                "chỉ rõ 3 bước chọn công cụ có giới hạn ngân sách."
            ),
            (
                "Giải thích cổng VERIFY & đối chiếu log HTTP 200 từ Ollama qwen2.5:7b "
                "(không suy 'có trace' thành 'đã gọi model')."
            ),
        ],
        "reference": "docs/defense/a88-react-archive.html",
    },
    {
        "id": "S3_REMEDIATION_3_ROLES_EXPORT",
        "title": "Khắc phục 3 vai trò (1.0.0 -> 1.1.0), đo lại độc lập & REWORK",
        "budget_seconds": 75,
        "talking_points": [
            (
                "Chỉ rõ phân tách vai trò: tư vấn duyệt -> kỹ thuật thực thi/đo lại "
                "-> người xác minh độc lập."
            ),
            (
                "Chứng minh công cụ thành công chưa tự biến thành Compliant: thiếu phần OS "
                "nên xác minh partial -> REWORK; xuất PDF/Excel/JSON khớp SHA-256."
            ),
        ],
        "reference": "work/defense-current/index.html",
    },
    {
        "id": "S4_BENCHMARK_AC06_AC11_GUARDRAILS",
        "title": "Đối chứng thực nghiệm, AC06 phỏng vấn & cơ chế fail-closed AC11",
        "budget_seconds": 60,
        "talking_points": [
            (
                "Mở experiment-results.html & ac06-c06-archive.html: nêu rõ nguyên tắc "
                "giữ nguyên nhãn, không suy bỏ sót thành absent."
            ),
            (
                "Nêu chốt chặn an toàn AC11 (mặc định BLOCKED/SIMULATION, hỗ trợ Hyper-V Direct "
                "& VMware Workstation + WinRM chỉ khi có allowlist/snapshot/duyệt)."
            ),
        ],
        "reference": "docs/defense/experiment-results.html",
    },
    {
        "id": "S5_HONEST_LIMITS_AND_QA",
        "title": "Tổng kết trung thực 11/15 AC, 4 hạng mục phụ thuộc ngoài & Q&A",
        "budget_seconds": 45,
        "talking_points": [
            (
                "Báo cáo trung thực 11/15 AC đạt; 4 AC phụ thuộc bên ngoài (AC03 bản quyền ISO, "
                "AC06 0/27 & AC13 0/2 nhãn chuyên gia, AC11 VM thật) giữ nguyên trạng thái."
            ),
            "Chốt bằng kết quả kiểm thử tự động và mời hội đồng đặt câu hỏi.",
        ],
        "reference": "docs/ACCEPTANCE.md",
    },
)


def canonical_sha256(payload: dict[str, Any]) -> str:
    body = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def run_rehearsal(
    *,
    output_path: Path,
    simulate: bool = False,
    check_archives: bool = True,
    input_fn: Callable[[str], str] = input,
    clock_fn: Callable[[], float] = time.monotonic,
    print_fn: Callable[[str], None] = print,
) -> dict[str, Any]:
    """Run a 5-segment timed rehearsal and write a SHA-256 verified JSON receipt."""
    archive_report: dict[str, Any] | None = None
    if check_archives:
        archive_report = verify_defense_archives()

    started_at = datetime.now(UTC).isoformat()
    segment_results: list[dict[str, Any]] = []
    total_elapsed = 0.0

    print_fn("=== DIỄN TẬP BẢO VỆ ĐỒ ÁN 5 PHÚT (300 GIÂY) ===")
    if archive_report is not None:
        status_text = "PASS" if archive_report["passed"] else "FAILED"
        print_fn(
            f"[Kiểm toàn vẹn 6 trang ngoại tuyến]: {status_text} "
            f"({archive_report['pages_checked']}/6 trang)"
        )

    for idx, seg in enumerate(DEFENSE_SEGMENTS, 1):
        print_fn(
            f"\n[{idx}/{len(DEFENSE_SEGMENTS)}] {seg['title']} "
            f"(Ngân sách: {seg['budget_seconds']}s | Tham chiếu: {seg['reference']})"
        )
        for point in seg["talking_points"]:
            print_fn(f"  - {point}")

        if simulate:
            elapsed = round(seg["budget_seconds"] * 0.9, 2)
        else:
            input_fn("  >> Nhấn Enter để BẮT ĐẦU chặng này...")
            t0 = clock_fn()
            input_fn("  >> Đang bấm giờ... Nhấn Enter khi KẾT THÚC chặng này...")
            elapsed = round(max(0.0, clock_fn() - t0), 2)

        delta = round(elapsed - seg["budget_seconds"], 2)
        total_elapsed = round(total_elapsed + elapsed, 2)
        within_budget = elapsed <= seg["budget_seconds"]
        flag = "ĐÚNG NGÂN SÁCH" if within_budget else f"VƯỢT +{delta}s"
        print_fn(f"  => Thời lượng chặng: {elapsed}s / {seg['budget_seconds']}s ({flag})")

        segment_results.append(
            {
                "id": seg["id"],
                "title": seg["title"],
                "budget_seconds": seg["budget_seconds"],
                "elapsed_seconds": elapsed,
                "delta_seconds": delta,
                "within_budget": within_budget,
                "reference": seg["reference"],
            }
        )

    finished_at = datetime.now(UTC).isoformat()
    receipt_body: dict[str, Any] = {
        "schema": "defense-rehearsal-5min-v1",
        "timing_mode": (
            "SIMULATED_DRY_RUN_NOT_LIVE_REHEARSAL" if simulate else "INTERACTIVE_LIVE_TIMER"
        ),
        "started_at": started_at,
        "finished_at": finished_at,
        "total_budget_seconds": TOTAL_BUDGET_SECONDS,
        "total_elapsed_seconds": total_elapsed,
        "within_total_budget": total_elapsed <= TOTAL_BUDGET_SECONDS,
        "offline_archives_verified": (
            bool(archive_report["passed"]) if archive_report is not None else None
        ),
        "offline_pages_checked": (
            int(archive_report["pages_checked"]) if archive_report is not None else None
        ),
        "segments": segment_results,
    }
    receipt = {
        **receipt_body,
        "receipt_sha256": canonical_sha256(receipt_body),
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print_fn(
        f"\n=== KẾT THÚC DIỄN TẬP: {total_elapsed}s / {TOTAL_BUDGET_SECONDS}s "
        f"| SHA-256: {receipt['receipt_sha256']} ==="
    )
    print_fn(f"Đã lưu biên bản thời lượng tại: {output_path}")
    return receipt


def verify_receipt(path: Path) -> bool:
    """Verify SHA-256 integrity of a saved rehearsal receipt JSON file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    recorded = data.get("receipt_sha256")
    if not isinstance(recorded, str):
        return False
    body = {k: v for k, v in data.items() if k != "receipt_sha256"}
    return canonical_sha256(body) == recorded


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "trial_outputs/defense_rehearsal_5min_receipt.json",
        help="Đường dẫn lưu biên bản thời lượng JSON kèm SHA-256.",
    )
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Chế độ không chờ phím (phải đi kèm --simulate cho kiểm thử tự động).",
    )
    parser.add_argument(
        "--simulate",
        action="store_true",
        help="Chạy mô phỏng thời lượng (gắn nhãn SIMULATED_DRY_RUN_NOT_LIVE_REHEARSAL).",
    )
    parser.add_argument(
        "--skip-archive-check",
        action="store_true",
        help="Bỏ qua bước kiểm SHA-256 6 trang ngoại tuyến trước khi bấm giờ.",
    )
    args = parser.parse_args()

    if args.non_interactive and not args.simulate:
        parser.error("--non-interactive yêu cầu đi kèm --simulate để tránh nhầm với diễn tập thật.")

    receipt = run_rehearsal(
        output_path=args.output,
        simulate=args.simulate,
        check_archives=not args.skip_archive_check,
    )
    return 0 if receipt["within_total_budget"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
