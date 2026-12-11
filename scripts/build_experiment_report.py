"""Render the public experiment Markdown as a portable, dependency-free defense page."""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/EXPERIMENT.md"
OUTPUT = ROOT / "docs/defense/experiment-results.html"


def inline(text: str) -> str:
    """Escape text and render the links, emphasis and code used by this report."""
    parts = []
    pattern = r"(`[^`]+`|\*\*[^*]+\*\*|\[[^\]]+\]\([^)]+\))"
    for token in re.split(pattern, text):
        link = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", token)
        if link:
            label, href = link.groups()
            if not href.startswith(("#", "http://", "https://")):
                href = "../" + href
            parts.append(f'<a href="{html.escape(href, quote=True)}">{html.escape(label)}</a>')
        elif token.startswith("`") and token.endswith("`"):
            parts.append("<code>" + html.escape(token[1:-1]) + "</code>")
        elif token.startswith("**") and token.endswith("**"):
            parts.append("<strong>" + html.escape(token[2:-2]) + "</strong>")
        else:
            parts.append(html.escape(token))
    return "".join(parts)


def render_markdown(text: str) -> str:
    """Render only this document's headings, paragraphs, tables, lists and code fences."""
    lines = text.splitlines()
    rendered = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        if line.startswith("```"):
            code = []
            index += 1
            while index < len(lines) and not lines[index].startswith("```"):
                code.append(lines[index])
                index += 1
            rendered.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>")
        elif match := re.match(r"^(#{1,6}) (.+)$", line):
            level, title = len(match[1]), match[2]
            anchor = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            rendered.append(f'<h{level} id="{anchor}">{inline(title)}</h{level}>')
        elif line.startswith("| "):
            table = []
            while index < len(lines) and lines[index].startswith("|"):
                cells = [cell.strip() for cell in lines[index].strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                    tag = "th" if not table else "td"
                    table.append(
                        "<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in cells) + "</tr>"
                    )
                index += 1
            rendered.append('<div class="table-scroll"><table>' + "".join(table) + "</table></div>")
            continue
        else:
            paragraph = [line]
            while index + 1 < len(lines) and lines[index + 1].strip():
                if lines[index + 1].startswith(("#", "|", "```")):
                    break
                index += 1
                paragraph.append(lines[index])
            rendered.append("<p>" + inline(" ".join(paragraph)) + "</p>")
        index += 1
    return "\n".join(rendered)


def build_page(source: Path = SOURCE) -> str:
    raw = source.read_bytes().replace(b"\r\n", b"\n")
    sha = hashlib.sha256(raw).hexdigest()
    capsule = {"EXPERIMENT.md": {"sha256": sha, "base64": base64.b64encode(raw).decode()}}
    shortcuts = []
    titles = re.findall(r"^## ([123]\. .+)$", raw.decode("utf8"), re.M)
    for title, label in zip(titles, ("1 · Chọn công cụ", "2 · Khắc phục", "3 · Đúng/sai")):
        anchor = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
        shortcuts.append(f'<a href="#{anchor}">{label}</a>')
    style = """body{font:18px/1.6 Arial,sans-serif;max-width:1300px;margin:24px auto;
padding:20px;color:#17202a}h1,h2{color:#103c58}h2{margin-top:48px;border-bottom:1px solid #ccd}
table{border-collapse:collapse;width:100%}th,td{border:1px solid #ccd;padding:10px;text-align:left;
vertical-align:top}th{background:#eef4fa}.table-scroll{overflow-x:auto}pre{background:#eef4fa;
padding:16px}pre,code{white-space:pre-wrap;overflow-wrap:anywhere;font-size:15px}a{color:#075da8}
.note{background:#fff6d8;padding:14px}nav{position:sticky;top:0;background:white;padding:10px;
border-bottom:1px solid #ccd}section{overflow-wrap:anywhere}@media print{nav{position:static}}
"""
    return (
        '<!doctype html><html lang="vi"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<title>Báo cáo kết quả thực nghiệm · ISO27001-AI-Agent</title>"
        f'<style>{style}</style><nav><a href="start.html">← Bắt đầu bảo vệ</a> · '
        '<a href="../EXPERIMENT.md">Bản Markdown gốc</a> · '
        + " · ".join(shortcuts)
        + "</nav>"
        '<p class="note">Báo cáo từ minh chứng đã lưu. Mở trang không gọi model, '
        "không thực thi hoặc thay quyết định của người thẩm định.</p>"
        f'<section id="experimental-results" data-source-sha256="{sha}">'
        + render_markdown(raw.decode("utf8"))
        + f"</section><p>SHA-256 Markdown gốc (chuẩn hóa LF): <code>{sha}</code></p>"
        + '<script type="application/json" id="archived-files">'
        + json.dumps(capsule, ensure_ascii=True)
        + "</script></html>\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the saved page without writing")
    args = parser.parse_args()
    expected = build_page().replace("\r\n", "\n")
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf8") != expected:
            print("FAIL: bản HTML chưa khớp EXPERIMENT.md; chạy lại script không có --check.")
            return 1
        print("PASS: báo cáo HTML khớp Markdown gốc và payload SHA-256.")
        return 0
    OUTPUT.write_text(expected, encoding="utf8", newline="\n")
    print(OUTPUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
