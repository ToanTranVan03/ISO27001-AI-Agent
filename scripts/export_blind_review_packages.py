"""Export clean, zero-leakage blind-review packages for AC06 (27 items) and AC13 (A.8.8 2 criteria).

Strictly strips all AI Agent conclusions, Qwen outputs, second-model labels, and designer keys.
Does NOT write any labels to real expert ledgers (`AC06` stays 0/27, `AC13` stays 0/2).
"""

# ruff: noqa: E501

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import prepare_a88_criterion_handoff as a88  # noqa: E402
from agent_core.a88_criteria import REQUIRED, VERSION  # noqa: E402
from prepare_ac06_handoff import export_packet as export_ac06_zip  # noqa: E402
from scripts.review_workbook import create as create_review_workbook  # noqa: E402

FORBIDDEN_LEAK_MARKERS = (
    "qwen",
    "model_assessment",
    "designer_verdicts",
    "second_model",
    "codex",
    "criterion_rubric_mismatch",
    "advisory_label",
)

AC06_GUIDE_MD = """# Hướng dẫn chấm độc lập AC06 (9 câu trả lời × 3 tiêu chí = 27 ý)

## 1. Mục đích và nguyên tắc chấm mù
- Bạn chỉ đọc bộ nguồn trung tính trong thư mục này (`cases.json` và `rubric.json`).
- Gói này **không chứa** bất kỳ kết quả nào của AI Agent, mô hình thứ hai hay đáp án thiết kế.
- Đề nghị **không xem** kết quả hệ thống trước khi hoàn thành và khóa phiếu chấm.

## 2. Cách điền phiếu (`phieu-ac06.csv` hoặc `phieu-ac06.xlsx`)
- Giữ nguyên 3 cột mã định danh đã điền sẵn (`packet_id`, `case_id`, `criterion`) và đúng đủ 27 dòng.
- Điền đầy đủ 7 cột còn lại:
  1. `reviewer`: Họ tên đầy đủ hoặc mã định danh thật của bạn (thống nhất trên cả 27 dòng).
  2. `label`: Chọn đúng 1 trong 3 nhãn:
     - `present`: Câu trả lời nêu rõ đúng ý tiêu chí.
     - `absent`: Câu trả lời không nêu ý này (hoặc phủ định thao tác an toàn).
     - `unclear`: Diễn đạt mơ hồ, chưa đủ rõ để khẳng định có/không.
  3. `citation`: Ghi theo đúng định dạng `<case_id>.answer: <đoạn trích nguyên văn trong câu trả lời>` (ví dụ `C01.answer: liên kết lạ yêu cầu nhập mật khẩu`).
  4. `rationale`: Lý do ngắn gọn giải thích vì sao chọn nhãn đó theo rubric.
  5. `started_at`: Thời điểm bắt đầu chấm theo chuẩn ISO 8601 có múi giờ, ví dụ `2026-12-18T09:00:00+07:00`.
  6. `submitted_at`: Thời điểm hoàn thành chấm theo chuẩn ISO 8601 có múi giờ (không sớm hơn `started_at`, không ở tương lai).
  7. `seen_system_result`: Ghi `no` nếu bạn chưa xem kết quả hệ thống trước khi khóa phiếu (ngược lại ghi `yes`).

## 3. Nộp phiếu
- Nếu điền bằng Excel (`phieu-ac06.xlsx`), lưu nguyên tệp `.xlsx` gửi lại điều phối viên (hoặc xuất CSV UTF-8 đúng tên cột như `phieu-ac06.csv`).
- Không chỉnh sửa nội dung tệp ZIP gốc `Goi-cham-doc-lap-AC06.zip`.
"""

AC13_RUBRIC_MD = f"""# Rubric nghiên cứu chấm độc lập A.8.8 ({VERSION})

Tài liệu này mô tả phạm vi chấm độc lập cho 2 tiêu chí của kiểm soát A.8.8 (Quản lý lỗ hổng kỹ thuật) trên đúng 3 tệp nguồn kỹ thuật đã khóa SHA-256 trong gói.

## Nhãn kết luận hợp lệ
- `Compliant`: Đủ bằng chứng hợp lệ theo yêu cầu tiêu chí và kết quả quan sát đạt.
- `Non-Compliant`: Đủ bằng chứng hợp lệ xác nhận sai lệch/không đạt theo yêu cầu tiêu chí.
- `Insufficient Evidence`: Thiếu nguồn bắt buộc, nguồn ngoài phạm vi tài sản/đích, hoặc dữ kiện mâu thuẫn chưa đủ kết luận đạt/không đạt.

## Yêu cầu từng tiêu chí
1. `periodic_vulnerability_scan` (Quét lỗ hổng định kỳ):
   - Yêu cầu: {REQUIRED['periodic_vulnerability_scan']}
2. `os_patch_verification` (Xác minh bản vá hệ điều hành):
   - Yêu cầu: {REQUIRED['os_patch_verification']}

## Quy tắc viện dẫn
- Mỗi tiêu chí cần viện dẫn ít nhất một tệp nguồn trong gói và đường dẫn JSON theo mẫu `<tên-tệp>.json:$.<trường>` (ví dụ `WEB-d755782d3355988b69fce1647d8b5abf.json:$.periodicity_confirmed`).
- Nếu dẫn nhiều trường, phân cách bằng dấu chấm phẩy (`;`).
"""

AC13_GUIDE_MD = """# Hướng dẫn chấm độc lập AC13 — Kiểm soát A.8.8 (2 tiêu chí)

## 1. Mục đích và nguyên tắc chấm mù
- Thư mục này chỉ chứa **3 tệp bằng chứng kỹ thuật gốc đã khóa SHA-256**, tài liệu rubric (`README-rubric.md`), bảng kiểm toàn vẹn (`manifest.json`) và phiếu trống (`phieu-cham.csv` / `phieu-cham.xlsx`).
- Gói này **đã lọc sạch tuyệt đối** mọi kết luận của AI Agent hay mô hình thứ hai.

## 2. Cách điền phiếu (`phieu-cham.csv` hoặc `phieu-cham.xlsx`)
- Giữ nguyên 5 cột khóa đã điền sẵn (`run_id`, `packet_sha256`, `rubric_version`, `rubric_sha256`, `criterion`) cho đủ 2 dòng tiêu chí:
  - `periodic_vulnerability_scan`
  - `os_patch_verification`
- Điền đầy đủ 7 cột trả lời:
  1. `reviewer`: Họ tên hoặc mã người chấm thật (thống nhất trên cả 2 dòng).
  2. `conclusion`: Chọn đúng 1 trong 3 giá trị: `Compliant`, `Non-Compliant`, hoặc `Insufficient Evidence`.
  3. `citations`: Ghi tên tệp nguồn trong gói kèm đường dẫn JSON theo mẫu `<tên-tệp>.json:$.<trường>` (nhiều viện dẫn cách nhau bởi dấu `;`).
  4. `rationale`: Nêu dữ kiện đọc được, quy tắc rubric áp dụng và phần còn thiếu (tối thiểu 10 ký tự).
  5. `started_at` và `submitted_at`: Thời điểm thực tế theo chuẩn ISO 8601 có múi giờ, ví dụ `2026-12-18T10:00:00+07:00`.
  6. `seen_agent_result`: Ghi `no` nếu chưa xem kết quả AI Agent của lượt này trước khi khóa phiếu (ngược lại ghi `yes`).

## 3. Nộp phiếu
- Gửi lại `phieu-cham.csv` (UTF-8) hoặc `phieu-cham.xlsx` đã điền cho điều phối viên.
- Không sửa tệp ZIP gốc `Goi-cham-doc-lap-AC13-A88.zip`.
"""


class _ArchivedFilesExtractor(HTMLParser):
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


def _extract_locked_a88_baseline_bytes(archive_html: Path, expected_sha: str) -> bytes:
    parser = _ArchivedFilesExtractor()
    parser.feed(archive_html.read_text(encoding="utf-8"))
    archived = json.loads(parser.payload)
    for item in archived.values():
        raw = base64.b64decode(item["base64"], validate=True)
        if hashlib.sha256(raw).hexdigest() == expected_sha:
            return raw
    raise ValueError(f"Không tìm thấy nguồn gốc khớp SHA-256 {expected_sha} trong {archive_html}.")


def _assert_zero_ai_leakage(directory: Path) -> None:
    """Scan all text/JSON/CSV files in exported blind package for forbidden AI markers."""
    for path in sorted(directory.rglob("*")):
        if not path.is_file() or path.suffix.lower() in (".zip", ".xlsx"):
            continue
        if path.name.startswith("HUONG_DAN_"):
            continue
        text = path.read_text(encoding="utf-8-sig").casefold()
        for marker in FORBIDDEN_LEAK_MARKERS:
            if marker in text:
                raise ValueError(f"Phát hiện rò rỉ nhãn/AI '{marker}' trong {path.name}!")


def export_ac06_package(
    target_dir: Path,
    *,
    fixture_path: Path = ROOT / "frontend-react/tests/ac06-answers.json",
    packet_id: str = "AC06-610-v1",
) -> dict[str, Any]:
    """Export clean AC06 27-item blind-review folder with ZIP, CSV, XLSX, and guide."""
    target_dir.mkdir(parents=True, exist_ok=True)
    zip_path = target_dir / "Goi-cham-doc-lap-AC06.zip"
    if zip_path.exists():
        zip_path.unlink()
    zip_sha = export_ac06_zip(fixture_path, zip_path, packet_id=packet_id)

    with ZipFile(zip_path) as zf:
        for member in ("cases.json", "rubric.json", "phieu-ac06.csv", "manifest.json"):
            (target_dir / member).write_bytes(zf.read(member))

    xlsx_path = target_dir / "phieu-ac06.xlsx"
    if xlsx_path.exists():
        xlsx_path.unlink()
    create_review_workbook(zip_path, zip_sha, xlsx_path)

    (target_dir / "HUONG_DAN_CHAM_AC06.md").write_text(AC06_GUIDE_MD, encoding="utf-8")
    _assert_zero_ai_leakage(target_dir)

    meta = {
        "package": "AC06_27_y",
        "packet_id": packet_id,
        "zip_file": zip_path.name,
        "zip_sha256": zip_sha,
        "csv_template": "phieu-ac06.csv",
        "xlsx_template": "phieu-ac06.xlsx",
        "expected_labels": 27,
        "ai_outputs_stripped": True,
    }
    (target_dir / "thong-tin-goi.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return meta


def export_ac13_a88_package(
    target_dir: Path,
    *,
    report_path: Path = ROOT / "docs/a8-results/a88-criterion-edge-1201.json",
    archive_html: Path = ROOT / "docs/defense/a88-react-archive.html",
) -> dict[str, Any]:
    """Export clean AC13 A.8.8 2-criterion blind-review folder with exact locked sources."""
    target_dir.mkdir(parents=True, exist_ok=True)
    run, anchors = a88.read_run(report_path)
    web_id = next(key for key in anchors if key.startswith("WEB-"))
    baseline_bytes = _extract_locked_a88_baseline_bytes(archive_html, anchors[web_id])

    rubric_bytes = AC13_RUBRIC_MD.encode("utf-8")
    rubric_sha = a88.sha256(rubric_bytes)
    locked = a88.metadata(run, anchors, rubric_sha256=rubric_sha)

    # Extract live sources from the locked report audit trail and verify exact SHA-256.
    tmp_baseline = target_dir / f"._{web_id}.tmp"
    try:
        tmp_baseline.write_bytes(baseline_bytes)
        sources = a88.read_sources(run, anchors, tmp_baseline)
    finally:
        tmp_baseline.unlink(missing_ok=True)

    for name, content in sources.items():
        a88.verify_source(name, content, locked)

    manifest = {**locked, "packet_sha256": a88.digest(locked)}
    form_bytes = a88.blank_form(manifest)
    manifest["form_sha256"] = a88.sha256(form_bytes)
    manifest_bytes = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")

    zip_path = target_dir / "Goi-cham-doc-lap-AC13-A88.zip"
    if zip_path.exists():
        zip_path.unlink()
    with ZipFile(zip_path, "x", compression=ZIP_DEFLATED) as zf:
        for name, raw in sorted(sources.items()):
            zf.writestr(name, raw)
            (target_dir / name).write_bytes(raw)
        zf.writestr(a88.RUBRIC, rubric_bytes)
        zf.writestr(a88.GUIDE, a88.INSTRUCTIONS.encode("utf-8"))
        zf.writestr(a88.FORM, form_bytes)
        zf.writestr(a88.MANIFEST, manifest_bytes)

    # Verify ZIP opens cleanly through prepare_a88_criterion_handoff.open_packet.
    a88.open_packet(zip_path, report_path, rubric_sha256=rubric_sha)

    (target_dir / a88.RUBRIC).write_bytes(rubric_bytes)
    (target_dir / a88.FORM).write_bytes(form_bytes)
    (target_dir / a88.MANIFEST).write_bytes(manifest_bytes)

    zip_sha = a88.sha256(zip_path.read_bytes())
    xlsx_path = target_dir / "phieu-cham.xlsx"
    if xlsx_path.exists():
        xlsx_path.unlink()
    create_review_workbook(zip_path, zip_sha, xlsx_path)

    (target_dir / "HUONG_DAN_CHAM_AC13_A88.md").write_text(AC13_GUIDE_MD, encoding="utf-8")
    _assert_zero_ai_leakage(target_dir)

    meta = {
        "package": "AC13_A88_2_tieu_chi",
        "run_id": run["job_id"],
        "zip_file": zip_path.name,
        "zip_sha256": zip_sha,
        "packet_sha256": manifest["packet_sha256"],
        "rubric_sha256": rubric_sha,
        "csv_template": a88.FORM,
        "xlsx_template": "phieu-cham.xlsx",
        "expected_criteria": 2,
        "sources": manifest["sources"],
        "ai_outputs_stripped": True,
    }
    (target_dir / "thong-tin-goi.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return meta


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-root",
        type=Path,
        default=ROOT / "trial_outputs/goi_gui_chuyen_gia",
        help="Thư mục gốc xuất 2 gói bàn giao chấm mù.",
    )
    args = parser.parse_args()
    ac06 = export_ac06_package(args.output_root / "AC06_27_y")
    ac13 = export_ac13_a88_package(args.output_root / "AC13_A88_2_tieu_chi")
    print(json.dumps({"ac06": ac06, "ac13": ac13}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
