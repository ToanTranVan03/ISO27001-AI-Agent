"""Archive superseded root docs while rewriting local links without dropping files."""

from __future__ import annotations

import argparse
import os
import re
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CORE = {
    "ACCEPTANCE.md",
    "CHOT_BAO_VE_A88_A819_A816.md",
    "CONTROL_56_DELIVERY_1212.md",
    "CONTROL_RECORD_RULES_56.md",
    "DOI_CHIEU_CUNG_TAI_SAN_EDGE_A88.md",
    "DOI_CHIEU_KIEM_KE_DEBIAN_A819.md",
    "DOI_CHIEU_LYNIS_LAB_A8.md",
    "EXPERIMENT.md",
    "HUONG_DAN_CLI_CHAM_MU.md",
    "IMPLEMENTATION_STATUS.md",
    "KHOA_TUAN9_TUAN10_TICH_HOP.md",
    "MA_TRAN_56_CONTROL.md",
    "REACT_MULTITOOL_1223.md",
    "INDEX.md",
}
TEXT_SUFFIXES = {
    ".md",
    ".html",
    ".py",
    ".js",
    ".jsx",
    ".json",
    ".yml",
    ".yaml",
    ".toml",
    ".ps1",
    ".txt",
}
MARKDOWN_LINK = re.compile(
    r"(?P<prefix>\]\()(?P<target><[^>]+>|[^\s)]+)(?P<tail>[^)]*)(?P<close>\))"
)
HTML_LINK = re.compile(
    r"(?P<attr>\b(?:href|src)\s*=\s*)(?P<quote>['\"])(?P<target>.*?)(?P=quote)", re.IGNORECASE
)


def map_paths() -> dict[Path, Path]:
    mapping = {
        path.resolve(): (DOCS / "archive" / path.name).resolve()
        for path in DOCS.glob("*.md")
        if path.name not in CORE
    }
    spec = (ROOT / "CODEX_BUILD_SPEC.md").resolve()
    if spec.exists():
        mapping[spec] = (DOCS / "archive" / "CODEX_BUILD_SPEC.md").resolve()
    destinations = list(mapping.values())
    if len(destinations) != len(set(destinations)):
        raise ValueError("Tên đích archive bị trùng.")
    if any(target.parent != (DOCS / "archive").resolve() for target in destinations):
        raise ValueError("Đường dẫn archive vượt ngoài docs/archive.")
    for source, target in mapping.items():
        if not target.exists():
            continue
        if not source.exists():
            raise FileExistsError(f"Tệp đích đã có nhưng nguồn không còn: {target}")
        raw = source.read_bytes()
        try:
            expected = rewrite_text(raw.decode("utf-8"), source, mapping).encode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"Nguồn không phải UTF-8: {source}") from exc
        if target.read_bytes() not in {raw, expected}:
            raise FileExistsError(f"Tệp đích archive không khớp bản nguồn; không ghi đè: {target}")
    return mapping


def rewrite_target(raw: str, source: Path, mapping: dict[Path, Path]) -> str:
    bracketed = raw.startswith("<") and raw.endswith(">")
    value = raw[1:-1] if bracketed else raw
    parts = urlsplit(value)
    if parts.scheme or parts.netloc or not parts.path:
        return raw
    old_source = source.resolve()
    new_source = mapping.get(old_source, old_source)
    old_target = (old_source.parent / unquote(parts.path)).resolve()
    new_target = mapping.get(old_target, old_target)
    if new_source == old_source and new_target == old_target:
        return raw
    relative = Path(os.path.relpath(new_target, new_source.parent)).as_posix()
    changed = urlunsplit(
        (parts.scheme, parts.netloc, quote(relative, safe="/._-~%"), parts.query, parts.fragment)
    )
    return f"<{changed}>" if bracketed else changed


def rewrite_text(text: str, source: Path, mapping: dict[Path, Path]) -> str:
    if source.suffix.lower() == ".md":

        def markdown(match: re.Match[str]) -> str:
            target = rewrite_target(match.group("target"), source, mapping)
            return f"{match.group('prefix')}{target}{match.group('tail')}{match.group('close')}"

        text = MARKDOWN_LINK.sub(markdown, text)
    elif source.suffix.lower() == ".html":

        def html(match: re.Match[str]) -> str:
            target = rewrite_target(match.group("target"), source, mapping)
            return f"{match.group('attr')}{match.group('quote')}{target}{match.group('quote')}"

        text = HTML_LINK.sub(html, text)
    for old, new in mapping.items():
        if old.parent == DOCS.resolve() and old.name in text:
            text = text.replace(f"docs/{old.name}", f"docs/archive/{old.name}")
            text = text.replace(f"docs\\{old.name}", f"docs\\archive\\{old.name}")
    if source.resolve() == (ROOT / "AGENTS.md").resolve():
        text = text.replace("Read `CODEX_BUILD_SPEC.md`", "Read `docs/archive/CODEX_BUILD_SPEC.md`")
    return text


def plan(mapping: dict[Path, Path]) -> None:
    spec_in_mapping = (ROOT / "CODEX_BUILD_SPEC.md").resolve() in mapping
    print(f"Tài liệu gốc cần lưu trữ: {len(mapping) - int(spec_in_mapping)}")
    print(f"CODEX_BUILD_SPEC cần chuyển: {int(spec_in_mapping)}")
    print(f"Giữ tại docs/: {len(CORE)} tài liệu chính (gồm INDEX.md)")
    for old, new in sorted(mapping.items(), key=lambda pair: pair[0].name.casefold()):
        print(f"{old.relative_to(ROOT)} -> {new.relative_to(ROOT)}")


def apply(mapping: dict[Path, Path]) -> None:
    files: list[Path] = []
    search_roots = [DOCS, ROOT / "tests", ROOT / "scripts", ROOT / "ke_hoach_nhat_ky_tuan"]
    files.extend(
        path
        for path in (
            ROOT / "README.md",
            ROOT / "CHANGELOG.md",
            ROOT / "AGENTS.md",
            ROOT / "CODEX_BUILD_SPEC.md",
        )
        if path.is_file()
    )
    for search_root in search_roots:
        if not search_root.exists():
            continue
        for base, directories, names in os.walk(search_root):
            directories[:] = [
                name
                for name in directories
                if name
                not in {".git", ".venv", "node_modules", "work", ".pytest_cache", "dist", "build"}
            ]
            for name in names:
                path = Path(base) / name
                if path.suffix.lower() in TEXT_SUFFIXES:
                    files.append(path)
    updated: dict[Path, bytes] = {}
    for source in files:
        try:
            text = source.read_bytes().decode("utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        changed = rewrite_text(text, source, mapping)
        if changed != text:
            updated[source] = changed.encode("utf-8")
    for source, raw in updated.items():
        destination = mapping.get(source.resolve(), source)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
    for source, destination in mapping.items():
        if source.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            source.replace(destination)
    print(
        f"Đã chuyển {len(mapping)} tệp; đã viết lại {len(updated)} tệp "
        "văn bản có liên kết/đường dẫn."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply", action="store_true", help="Thực hiện chuyển tệp sau khi kiểm tra kế hoạch."
    )
    args = parser.parse_args()
    mapping = map_paths()
    plan(mapping)
    if args.apply:
        apply(mapping)
    else:
        print("Chế độ xem trước; thêm --apply để chuyển tệp.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
