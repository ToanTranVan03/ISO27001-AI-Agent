"""Local, bounded OCR. Extracted words are untrusted data, never compliance facts."""

from __future__ import annotations

import csv
import json
import subprocess
import threading
import time
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from uuid import uuid4

from PIL import Image, ImageOps

IMAGE_TAG = "iso-evidence-ocr:1"
VISUAL_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}
MAX_PIXELS = 20_000_000
MAX_OCR_PAGES = 8
_OCR_SLOTS = threading.BoundedSemaphore(2)


def recognize(image: Image.Image) -> list[dict]:
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    name = "iso-ocr-" + uuid4().hex
    command = [
        "docker",
        "run",
        "--rm",
        "--name=" + name,
        "--pull=never",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--memory=256m",
        "--cpus=1",
        "--pids-limit=64",
        "--tmpfs=/tmp:rw,noexec,nosuid,size=32m",
        "-i",
        IMAGE_TAG,
        "stdin",
        "stdout",
        "-l",
        "vie+eng",
        "--psm",
        "6",
        "tsv",
    ]
    if not _OCR_SLOTS.acquire(timeout=2):
        raise ValueError("OCR đang bận; thử lại sau khi lượt đọc hiện tại hoàn tất.")
    try:
        result = subprocess.run(
            command, input=buffer.getvalue(), capture_output=True, timeout=20, check=True
        )
    except (OSError, subprocess.SubprocessError) as exc:
        try:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=10)
        except (OSError, subprocess.SubprocessError):
            pass
        raise ValueError(
            "OCR cục bộ chưa sẵn sàng hoặc quá thời gian. Bật Docker và build "
            "docker/ocr.Dockerfile theo README; không gửi tài liệu ra dịch vụ ngoài."
        ) from exc
    finally:
        _OCR_SLOTS.release()
    if len(result.stdout) > 2_000_000:
        raise ValueError("Kết quả OCR quá lớn; chia nhỏ tài liệu.")
    words = []
    for row in csv.DictReader(StringIO(result.stdout.decode("utf-8")), delimiter="\t"):
        if row.get("level") != "5" or not row.get("text", "").strip():
            continue
        confidence = float(row["conf"])
        if confidence < 0:
            continue
        words.append(
            {
                "value": row["text"],
                "confidence": confidence,
                "box": [int(row[k]) for k in ("left", "top", "width", "height")],
                "line": [int(row[k]) for k in ("block_num", "par_num", "line_num")],
            }
        )
    return words


def _read_visual(filename: str, raw: bytes) -> dict:
    extension = Path(filename).suffix.lower()
    if extension not in VISUAL_EXTENSIONS or not raw or len(raw) > 15 * 1024 * 1024:
        raise ValueError("Nguồn ảnh/PDF không hợp lệ hoặc vượt 15MB.")
    pages, entries, texts = [], [], []
    deadline, ocr_count = time.monotonic() + 90, 0

    def add_page(number: int, native: str, image_factory) -> None:
        nonlocal ocr_count
        from evidence_collectors.source_quality import text_quality

        if text_quality(native)["usable"]:
            texts.append(native)
            entries.append({"location": {"page": number, "method": "pdf-text"}, "value": native})
            pages.append({"page": number, "method": "pdf-text", "confidence": None})
            return
        ocr_count += 1
        if ocr_count > MAX_OCR_PAGES or time.monotonic() > deadline:
            raise ValueError("Vượt ngân sách OCR 8 trang/90 giây; chia nhỏ tài liệu.")
        image = image_factory()
        if image.width * image.height > MAX_PIXELS:
            raise ValueError("Ảnh vượt 20 triệu điểm ảnh; giảm kích thước trước khi nộp.")
        best, best_angle, best_score = [], 0, -1.0
        for angle in (0, 90, 180, 270):
            if time.monotonic() > deadline:
                raise ValueError("OCR quá 90 giây; chia nhỏ tài liệu.")
            words = recognize(image if angle == 0 else image.rotate(angle, expand=True))
            score = (sum(w["confidence"] for w in words) / len(words)) if words else 0
            if score * min(len(words), 10) > best_score:
                best, best_angle, best_score = words, angle, score * min(len(words), 10)
            if len(words) >= 5 and score >= 85:
                break
        confidence = sum(w["confidence"] for w in best) / len(best) if best else 0
        lines = {}
        for word in best:
            lines.setdefault(tuple(word["line"]), []).append(word["value"])
            entries.append(
                {
                    "location": {
                        "page": number,
                        "method": "tesseract-tsv",
                        "box_pixels": word["box"],
                        "rotation_ccw": best_angle,
                        "confidence": word["confidence"],
                    },
                    "value": word["value"],
                }
            )
        text = "\n".join(" ".join(line) for line in lines.values())
        texts.append(text)
        pages.append(
            {
                "page": number,
                "method": "tesseract-tsv",
                "confidence": confidence,
                "rotation_ccw": best_angle,
                "word_count": len(best),
                "unclear": confidence < 70 or not text_quality(text)["usable"],
            }
        )

    if extension == ".pdf":
        from pypdf import PdfReader

        document = PdfReader(BytesIO(raw))
        if document.is_encrypted or not 1 <= len(document.pages) <= 100:
            raise ValueError("PDF mã hóa hoặc vượt giới hạn 100 trang.")

        def render(number):
            import pypdfium2

            with pypdfium2.PdfDocument(raw) as pdf:
                page = pdf[number - 1]
                if page.get_width() * page.get_height() * 4 > MAX_PIXELS:
                    raise ValueError("Trang PDF quá lớn để OCR an toàn.")
                bitmap = page.render(scale=2)
                image = bitmap.to_pil().copy()
                bitmap.close()
                page.close()
                return image

        for number, page in enumerate(document.pages, 1):
            add_page(number, page.extract_text() or "", lambda n=number: render(n))
    else:
        with Image.open(BytesIO(raw)) as original:
            if (
                original.format not in ("PNG", "JPEG")
                or original.width * original.height > MAX_PIXELS
            ):
                raise ValueError("Chỉ nhận PNG/JPEG tĩnh tối đa 20 triệu điểm ảnh.")
            if getattr(original, "n_frames", 1) != 1:
                raise ValueError("Ảnh nhiều khung chưa hỗ trợ; nộp từng trang.")
            image = ImageOps.exif_transpose(original).convert("RGB")
        add_page(1, "", lambda: image)
    text = "\n\n".join(texts)
    if len(text) > 100_000 or len(json.dumps(entries, ensure_ascii=False)) > 1_000_000:
        raise ValueError("Nội dung/tọa độ OCR quá lớn; chia nhỏ nguồn.")
    return {
        "text": text,
        "reader_version": "visual-reader-v1",
        "file": filename,
        "original_sha256": sha256(raw).hexdigest(),
        "authenticity_verified": False,
        "entries": entries,
        "extraction": {
            "engine": "tesseract-vie-eng" if ocr_count else "pypdf",
            "pages": pages,
            "page_count": len(pages),
            "ocr_pages": ocr_count,
            "review_required": bool(ocr_count),
            "reading_confirmed": False,
            "unclear_pages": [p["page"] for p in pages if p.get("unclear")],
            "completeness_verified": False,
            "note": "OCR không xác nhận đúng chữ, đủ trang, tính thật hoặc đạt tiêu chí.",
        },
    }


def read_visual(filename: str, raw: bytes) -> dict:
    from pypdf.errors import PyPdfError

    try:
        return _read_visual(filename, raw)
    except (PyPdfError, OSError, Image.DecompressionBombError) as exc:
        raise ValueError("Ảnh/PDF hỏng hoặc không thể đọc; nộp bản gốc rõ và đủ trang.") from exc
