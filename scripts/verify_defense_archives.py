"""Verify portable defense evidence only. No stopwatch or simulated timing."""
import argparse
import base64
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFENSE_DIR = ROOT / 'docs/defense'
OFFLINE_PAGES = (
    'start.html', 'a88-react-archive.html', 'a819-catalog-archive.html',
    'ac06-c06-archive.html', 'a813-restore-archive.html', 'experiment-results.html',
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
    """Verify page SHA-256 and exact embedded payload hashes across the portable report set."""
    try:
        expected = json.loads((folder / "archive-integrity.json").read_text(encoding="utf8"))["sha256_lf"]
        if not isinstance(expected, dict):
            raise ValueError('Manifest thiếu bảng hash trang.')
    except (OSError, ValueError, KeyError) as exc:
        return {'passed': False, 'pages_checked': 0, 'pages': [],
                'errors': [f'Không đọc được manifest toàn vẹn: {exc}']}
    pages: list[dict[str, Any]] = []
    errors: list[str] = []
    for name in OFFLINE_PAGES:
        path = folder / name
        if not path.is_file():
            errors.append(f"Thiếu trang ngoại tuyến: {name}")
            continue
        raw = path.read_bytes()
        page_sha = hashlib.sha256(raw).hexdigest()
        canonical_sha = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        if canonical_sha != expected.get(name):
            errors.append(f"{name}: sai hash trang theo manifest (chuẩn hóa LF).")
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
                "sha256_lf": canonical_sha,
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

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, default=DEFENSE_DIR)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = verify_defense_archives(args.folder)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
