"""Reopen or create the explicitly isolated A.8.8 defense demo. Never restore the main DB."""
import argparse
import html
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PORT = 8002


def write_index(receipt_path):
    from run_isolated_acceptance import validate_database
    receipt = json.loads(receipt_path.read_text(encoding='utf8'))
    if not receipt.get('passed') or not receipt.get('test_data_only'):
        raise ValueError('Chưa có nghiệm thu lab hợp lệ')
    validate_database(receipt['database'], 'operational_database_never_used')
    draft = receipt['retained_a88_draft']
    for key in ('assessment_id', 'job_id', 'finding_id'):
        from uuid import UUID
        UUID(draft[key])
    url = (f'http://127.0.0.1:{PORT}/#view=scope56&control=A.8.8'
           f'&assessment={draft["assessment_id"]}&job={draft["job_id"]}')
    finding = url + '&finding=' + draft['finding_id']
    directory = ROOT/'work'/receipt['database']
    links = ''.join(f'<li><a href="{html.escape((directory/name).as_uri())}">{name}</a></li>'
                    for name in ('a88-defense-proof.json', 'a88-ollama.jsonl',
                                 'a88-defense-final.json', 'a88-defense-final.pdf', 'a88-defense-final.xlsx')
                    if (directory/name).is_file())
    target = ROOT/'work/defense-current/index.html'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('<!doctype html><html lang="vi"><meta charset="utf-8">'
        '<title>Demo A.8.8 cô lập</title><style>body{font:20px/1.6 Arial;max-width:1000px;margin:40px auto}</style>'
        '<h1>Demo A.8.8 · DB thử cô lập</h1><p>Không phải hồ sơ vận hành hoặc nhãn chuyên gia.</p>'
        f'<p><a href="{html.escape(url)}">1. Báo cáo ReAct</a> · '
        f'<a href="{html.escape(finding)}">2. Phê duyệt → đo lại → REWORK</a></p>'
        f'<p>Mã lượt: {draft["job_id"]}</p><p>Tài khoản thử được tạo riêng; xem tại máy bằng '
        '<code>scripts/Start-Defense.ps1 -ShowAccess</code>. Không gửi thông tin truy cập lên Git.</p>'
        '<p>Trước khi chạy lại ứng dụng đã 1.1.0, hãy tạo DB thử mới; không sửa nguồn đầu.</p>'
        f'<ul>{links}</ul><p><a href="../../docs/defense/start.html">Minh chứng ngoại tuyến</a></p></html>', encoding='utf8')
    return target


def main():
    from dotenv import load_dotenv
    load_dotenv(ROOT/'.env')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--create', action='store_true')
    parser.add_argument('--show-access', action='store_true')
    args = parser.parse_args()
    receipt = ROOT/'work/defense-current/receipt.json'
    if args.create:
        if receipt.exists():
            parser.error('Đã có biên nhận; mở lại không tạo trùng hoặc ghi đè.')
        trial = ROOT/'work/defense-trials'/uuid4().hex/'receipt.json'
        trial.parent.mkdir(parents=True, exist_ok=False)
        subprocess.run([sys.executable, '-X', 'utf8', 'run_isolated_acceptance.py', '--execute',
                        '--a88-react-only', '--a88-react-remediation', '--defense-demo',
                        '--keep-a88-draft', '--defense-port', str(PORT), '--headed',
                        '--output', str(trial), '--artifact-dir', str(trial.parent/'browser')],
                       cwd=ROOT, check=True)
        # A failed attempt remains in its own folder and never becomes the
        # current demo pointer or prevents a later authorized fresh attempt.
        write_index(trial)
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_bytes(trial.read_bytes())
    if not receipt.is_file():
        parser.error('Chưa có DB demo tại máy. Chạy scripts/Start-Defense.ps1 -Create; cần Docker/Ollama/PostgreSQL.')
    index = write_index(receipt)
    print(f'Mở {index}')
    if args.show_access:
        if os.name != 'nt':
            parser.error('Thông tin truy cập được bảo vệ bằng Windows DPAPI trên tài khoản tạo demo.')
        data = json.loads(receipt.read_text(encoding='utf8'))
        access = ROOT/'work'/data['database']/'a88-access.dpapi'
        subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command',
                        '$s=[Console]::In.ReadToEnd() | ConvertTo-SecureString; '
                        '$p=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($s); '
                        'try{[Runtime.InteropServices.Marshal]::PtrToStringBSTR($p)}'
                        'finally{[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($p)}'],
                       input=access.read_text(encoding='utf8'), text=True, check=True)
        return
    if not args.create:
        from run_isolated_acceptance import resume_a88_handoff
        resume_a88_handoff(receipt, PORT)


class StartupError(ValueError):
    """Safe diagnostic for display on the console."""


def preflight(create):
    """Check only dependencies required for this operation. Never seed on resume."""
    import socket
    from scripts.check_frontend_build import check
    try:
        check(ROOT)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        raise StartupError("Giao diện thiếu hoặc cũ. Chạy npm.cmd --prefix frontend-react run build.") from exc
    with socket.socket() as probe:
        try:
            probe.bind(("127.0.0.1", PORT))
        except OSError as exc:
            raise StartupError("Cổng 8002 đang bận. Kiểm tra đúng phiên thử trước khi mở lại, không tắt dịch vụ khác.") from exc
    if create:
        from scripts.check_local_services import main as services
        from evidence_collectors.a88_live_reads import ASSET, IMAGE, docker_read
        if services():
            raise StartupError("Kiểm tra PostgreSQL cục bộ và Ollama với qwen2.5:7b trước khi tạo demo.")
        identity = docker_read(("inspect", "--type", "container", "--format",
                                "{{.Id}} {{.Image}} {{.State.Running}}", ASSET), 5)
        if identity.split() != [ASSET, IMAGE, "true"]:
            raise StartupError("Container Debian lab chưa chạy hoặc không đúng tài sản và image được phép.")


if __name__ == '__main__':
    import psycopg
    try:
        if '--show-access' not in sys.argv and '--help' not in sys.argv and '-h' not in sys.argv:
            preflight('--create' in sys.argv)
        main()
    except (psycopg.Error, KeyError, OSError, ValueError, subprocess.SubprocessError) as exc:
        if isinstance(exc, StartupError):
            print(str(exc), file=sys.stderr)
        print("Không mở được demo. Kiểm tra Docker, PostgreSQL, cổng 8002 và biên nhận DB thử. "
              "Không sửa DB chính. Mở docs/defense/start.html để xem bản lưu.", file=sys.stderr)
        sys.exit(2)
