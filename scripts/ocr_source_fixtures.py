"""Synthetic scans for local OCR acceptance; no personnel or operational records."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def create(output: Path) -> None:
    import matplotlib

    output.mkdir(parents=True, exist_ok=False)
    paths = [
        Path("C:/Windows/Fonts/arial.ttf"),
        Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf",
    ]
    font = ImageFont.truetype(str(next(p for p in paths if p.exists())), 38)
    image = Image.new("RGB", (1800, 850), "white")
    draw = ImageDraw.Draw(image)
    lines = [
        "DỮ LIỆU MÔ PHỎNG · SYNTHETIC OCR DOCUMENT",
        "BIÊN BẢN KIỂM TRA HỒ SƠ AN TOÀN THÔNG TIN",
        "Employee HR-017 · Assessment period 2026-12",
        "Hồ sơ đào tạo được tiếp nhận ngày 12/12/2026.",
        "Phải đối chiếu văn bản trích xuất với bản gốc.",
    ]
    for i, line in enumerate(lines):
        draw.text((65, 70 + i * 95), line, font=font, fill="black")
    image.save(output / "scan.png")
    image.save(output / "scan.jpg", quality=90)
    image.save(output / "scan.pdf", "PDF")
    image.rotate(90, expand=True).save(output / "rotated.png")
    image.filter(ImageFilter.GaussianBlur(12)).save(output / "blurred.png")
    blank = Image.new("RGB", image.size, "white")
    blank.save(output / "blank.png")
    image.save(output / "blank-page.pdf", "PDF", save_all=True, append_images=[blank])
    # We know this fixture omits a page. The reader must NOT claim completeness.
    image.save(output / "missing-page.pdf", "PDF")
    (output / "broken.pdf").write_bytes((output / "scan.pdf").read_bytes()[:120])
    manifest = {
        "is_synthetic": True,
        "expected_text": lines,
        "limits": "Missing physical pages cannot be inferred from a scan alone",
        "sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in output.iterdir()},
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    create(parser.parse_args().output)
