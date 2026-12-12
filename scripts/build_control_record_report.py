"""Render the bounded 56-control delivery matrix for offline presentation."""
from pathlib import Path
from hashlib import sha256
import argparse
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.build_experiment_report import render_markdown  # noqa: E402

SOURCE=ROOT/'docs/CONTROL_56_DELIVERY_1212.md'
OUTPUT=ROOT/'docs/defense/control-records-56.html'


def build_page() -> str:
    raw=SOURCE.read_bytes().replace(b'\r\n',b'\n')
    return ('<!doctype html><html lang="vi"><meta charset="utf-8"><title>Luật hồ sơ 56 control</title>'
        '<style>body{font:17px/1.5 Arial;margin:24px;color:#17202a}table{border-collapse:collapse;width:100%}'
        'td,th{padding:8px;border:1px solid #aaa;text-align:left;vertical-align:top}.table-scroll{overflow:auto}'
        'code{font-size:14px;overflow-wrap:anywhere}pre{padding:12px;background:#eef4fa;white-space:pre-wrap}</style>'
        '<p><a href="start.html">← Bắt đầu bảo vệ</a> · <a href="../CONTROL_56_DELIVERY_1212.md">Markdown gốc</a></p>'
        f'<main data-source-sha256="{sha256(raw).hexdigest()}">'+render_markdown(raw.decode('utf-8'))+'</main></html>\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    page=build_page()
    if args.check:
        raise SystemExit(0 if OUTPUT.exists() and OUTPUT.read_text(encoding='utf-8')==page else 1)
    OUTPUT.write_text(page,encoding='utf-8',newline='\n');print(OUTPUT.relative_to(ROOT))
