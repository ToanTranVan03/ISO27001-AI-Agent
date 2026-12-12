"""Document Evidence Parser.

Extracts text from PDF, DOCX, and XLSX files for the AI Agent COLLECT node.
Handles encrypted PDFs fail-closed (`PDF_ENCRYPTED_PASSWORD_REQUIRED`) and
detects scanned/low-text PDFs with an optional offline OCR hook
(`NEEDS_OCR_ENGINE` when no local OCR engine is installed).
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

MAX_DOCUMENT_CHARS = 100_000
PDF_ENCRYPTED_ERROR_CODE = "PDF_ENCRYPTED_PASSWORD_REQUIRED"
PDF_NEEDS_OCR_ERROR_CODE = "NEEDS_OCR_ENGINE"
LOW_TEXT_CHARS_PER_PAGE = 20


class DocumentParseError(ValueError):
    """Structured parse error that stays backwards-compatible with ValueError."""

    def __init__(
        self,
        message: str,
        *,
        error_code: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.details: dict[str, Any] = dict(details or {})


def _is_encryption_exception(exc: Exception) -> bool:
    name = type(exc).__name__.lower()
    text = str(exc).lower()
    return (
        "password" in name
        or "decrypt" in name
        or "encrypt" in name
        or "password" in text
        or "encrypted" in text
        or "cryptography" in text
        and "aes" in text
    )


def _available_local_ocr_engine() -> str | None:
    """Detect whether an offline local OCR engine is available without network calls."""
    try:
        import pypdfium2  # noqa: F401
        import rapidocr_onnxruntime  # noqa: F401

        return "rapidocr_onnxruntime"
    except ImportError:
        pass
    try:
        import pypdfium2  # noqa: F401
        import pytesseract

        pytesseract.get_tesseract_version()
        return "pytesseract"
    except Exception:
        return None


def _run_local_ocr(content: bytes) -> tuple[str | None, str | None]:
    """Run strictly offline local OCR on PDF bytes if a local OCR engine is installed."""
    engine = _available_local_ocr_engine()
    if engine is None:
        return None, None
    try:
        import pypdfium2 as pdfium

        pdf = pdfium.PdfDocument(content)
        page_texts: list[str] = []
        try:
            if engine == "rapidocr_onnxruntime":
                from rapidocr_onnxruntime import RapidOCR

                ocr = RapidOCR()
                for page in pdf:
                    bitmap = page.render(scale=2.0)
                    pil_image = bitmap.to_pil()
                    result, _ = ocr(pil_image)
                    lines = [str(item[1]) for item in (result or []) if len(item) >= 2]
                    page_texts.append("\n".join(lines))
            elif engine == "pytesseract":
                import pytesseract

                for page in pdf:
                    bitmap = page.render(scale=2.0)
                    pil_image = bitmap.to_pil()
                    page_texts.append(str(pytesseract.image_to_string(pil_image) or ""))
        finally:
            pdf.close()
        combined = "\n".join(part for part in page_texts if part.strip()).strip()
        return (combined or None), engine
    except Exception:
        return None, engine


def inspect_pdf_document(content: bytes, *, run_ocr: bool = True) -> dict[str, Any]:
    """Inspect PDF bytes for encryption, extract page texts, and detect scanned/low-text PDFs."""
    from pypdf import PdfReader

    try:
        reader = PdfReader(BytesIO(content))
    except Exception as exc:
        if _is_encryption_exception(exc):
            raise DocumentParseError(
                f"{PDF_ENCRYPTED_ERROR_CODE}: Tệp PDF có mật khẩu bảo vệ, chưa hỗ trợ giải mã.",
                error_code=PDF_ENCRYPTED_ERROR_CODE,
                details={"encrypted": True},
            ) from exc
        raise ValueError(f"Không thể đọc tệp PDF: {exc}") from exc

    if reader.is_encrypted:
        raise DocumentParseError(
            f"{PDF_ENCRYPTED_ERROR_CODE}: Tệp PDF có mật khẩu bảo vệ, chưa hỗ trợ giải mã.",
            error_code=PDF_ENCRYPTED_ERROR_CODE,
            details={"encrypted": True},
        )

    page_count = len(reader.pages)
    if page_count == 0:
        raise ValueError("PDF không có trang nào.")

    image_pages: list[int] = []
    pypdf_pages: list[str] = []
    for index, page in enumerate(reader.pages, 1):
        try:
            page_text = page.extract_text() or ""
        except Exception as exc:
            if _is_encryption_exception(exc):
                raise DocumentParseError(
                    f"{PDF_ENCRYPTED_ERROR_CODE}: Tệp PDF có mật khẩu bảo vệ, chưa hỗ trợ giải mã.",
                    error_code=PDF_ENCRYPTED_ERROR_CODE,
                    details={"encrypted": True},
                ) from exc
            raise
        pypdf_pages.append(page_text)
        try:
            has_images = bool(getattr(page, "images", None))
        except Exception:
            has_images = False
        if not has_images:
            try:
                resources = page.get("/Resources") or {}
                xobjects = resources.get("/XObject") if hasattr(resources, "get") else None
                if xobjects and hasattr(xobjects, "get_object"):
                    xobjects = xobjects.get_object()
                if isinstance(xobjects, dict):
                    for obj in xobjects.values():
                        resolved = obj.get_object() if hasattr(obj, "get_object") else obj
                        if hasattr(resolved, "get") and resolved.get("/Subtype") == "/Image":
                            has_images = True
                            break
            except Exception:
                pass
        if has_images:
            image_pages.append(index)

    pages = pypdf_pages
    try:
        import pdfplumber

        with pdfplumber.open(BytesIO(content)) as pdf:
            plumber_pages: list[str] = []
            for idx, plumber_page in enumerate(pdf.pages, 1):
                text = plumber_page.extract_text(x_tolerance=3, y_tolerance=3) or ""
                for table in plumber_page.extract_tables() or []:
                    rows = [" | ".join(cell or "" for cell in row) for row in table]
                    text += "\n" + "\n".join(rows)
                if getattr(plumber_page, "images", None) and idx not in image_pages:
                    image_pages.append(idx)
                plumber_pages.append(text)
            if plumber_pages:
                pages = plumber_pages
    except ImportError:
        pass
    except Exception as exc:
        if _is_encryption_exception(exc):
            raise DocumentParseError(
                f"{PDF_ENCRYPTED_ERROR_CODE}: Tệp PDF có mật khẩu bảo vệ, chưa hỗ trợ giải mã.",
                error_code=PDF_ENCRYPTED_ERROR_CODE,
                details={"encrypted": True},
            ) from exc

    image_pages.sort()
    combined = "\n".join(pages).strip()
    non_ws_chars = sum(1 for ch in combined if not ch.isspace())
    scanned_or_low_text = (
        (bool(image_pages) and non_ws_chars < LOW_TEXT_CHARS_PER_PAGE * page_count)
        or non_ws_chars < LOW_TEXT_CHARS_PER_PAGE
    )

    ocr_used = False
    ocr_engine: str | None = None
    ocr_status = "NOT_NEEDED"
    if scanned_or_low_text:
        if run_ocr:
            ocr_text, ocr_engine = _run_local_ocr(content)
            if ocr_text:
                combined = ocr_text
                pages = [ocr_text]
                ocr_used = True
                ocr_status = "OCR_APPLIED"
            else:
                ocr_status = PDF_NEEDS_OCR_ERROR_CODE
        else:
            ocr_status = PDF_NEEDS_OCR_ERROR_CODE

    return {
        "text": combined,
        "pages": pages,
        "page_count": page_count,
        "image_pages": image_pages,
        "extracted_chars": non_ws_chars,
        "scanned_or_low_text": scanned_or_low_text,
        "ocr_used": ocr_used,
        "ocr_status": ocr_status,
        "ocr_engine": ocr_engine,
    }


def _extract_pdf(content: bytes) -> str:
    """Trích xuất text từ PDF, xử lý mật khẩu fail-closed và phát hiện PDF quét/OCR."""
    info = inspect_pdf_document(content, run_ocr=True)
    if info["ocr_status"] == PDF_NEEDS_OCR_ERROR_CODE:
        raise DocumentParseError(
            f"{PDF_NEEDS_OCR_ERROR_CODE}: Tài liệu PDF là bản quét ảnh hoặc quá ít chữ "
            f"({info['extracted_chars']} ký tự / {info['page_count']} trang) và máy chưa có "
            "engine OCR ngoại tuyến. Không tự suy diễn nội dung.",
            error_code=PDF_NEEDS_OCR_ERROR_CODE,
            details={
                "ocr_status": PDF_NEEDS_OCR_ERROR_CODE,
                "ocr_used": False,
                "scanned_or_low_text": True,
                "page_count": info["page_count"],
                "image_pages": info["image_pages"],
                "extracted_chars": info["extracted_chars"],
            },
        )
    return str(info["text"])


def _extract_docx(content: bytes) -> str:
    """Trích xuất text từ DOCX (đoạn văn + bảng)."""
    from docx import Document

    document = Document(BytesIO(content))
    paragraphs = [p.text for p in document.paragraphs]
    tables = [
        "\n".join(" | ".join(cell.text for cell in row.cells) for row in table.rows)
        for table in document.tables
    ]
    return "\n".join(paragraphs + tables)


def extract_document_text(filename: str, content: bytes) -> str:
    """Public API — nhận filename và raw bytes, trả về văn bản thuần."""
    extension = Path(filename).suffix.lower()

    try:
        if extension == ".pdf":
            text = _extract_pdf(content)
        elif extension == ".docx":
            text = _extract_docx(content)
        elif extension == ".xlsx":
            from zipfile import ZipFile

            with ZipFile(BytesIO(content)) as archive:
                if sum(i.file_size for i in archive.infolist()) > 40 * 1024 * 1024:
                    raise ValueError("XLSX giải nén vượt 40MB.")
            from openpyxl import load_workbook

            workbook = load_workbook(
                BytesIO(content), read_only=True, data_only=False, keep_links=False
            )
            parts = []
            characters = 0
            cells = 0
            try:
                for sheet in workbook:
                    parts.append("Sheet: " + sheet.title)
                    for row in sheet.iter_rows():
                        values = []
                        for cell in row:
                            cells += 1
                            if cells > 200000:
                                raise ValueError("XLSX vượt giới hạn 200000 ô.")
                            if cell.value is not None:
                                value = str(cell.value)
                                if cell.data_type == "f":
                                    value = "[FORMULA_NOT_EXECUTED] " + value
                                values.append(value)
                        line = " | ".join(values)
                        characters += len(line)
                        if characters > MAX_DOCUMENT_CHARS:
                            raise ValueError("XLSX vượt giới hạn nội dung; chia nhỏ nguồn.")
                        if line:
                            parts.append(line)
            finally:
                workbook.close()
            text = "\n".join(parts)
        else:
            raise ValueError(
                f"Định dạng '{extension}' không được hỗ trợ. Chỉ chấp nhận PDF và DOCX."
            )
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(
            f"Không thể trích xuất văn bản từ file '{extension or 'không rõ định dạng'}': {exc}"
        ) from exc

    text = text.strip()

    if not text:
        raise ValueError("Tài liệu không chứa văn bản trích xuất được.")
    from evidence_collectors.source_quality import text_quality

    if not text_quality(text)["usable"]:
        raise ValueError(
            "Nội dung trích xuất quá ít hoặc chủ yếu là ký tự lặp. "
            "Kiểm tra tài liệu gốc/OCR và nộp nguồn có nội dung; chưa lưu làm bằng chứng đánh giá."
        )

    if len(text) > MAX_DOCUMENT_CHARS:
        raise ValueError(
            f"Văn bản trích xuất vượt quá giới hạn {MAX_DOCUMENT_CHARS:,} ký tự. "
            "Vui lòng chia nhỏ tài liệu."
        )

    return text
