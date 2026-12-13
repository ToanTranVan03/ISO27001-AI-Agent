"""Acceptance through the real React/API/PostgreSQL path, fixed mock Windows transport."""
import argparse
from datetime import datetime, timezone
from io import BytesIO
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time

import httpx
from openpyxl import load_workbook
from psycopg.conninfo import conninfo_to_dict
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--headed', action='store_true')
    args = parser.parse_args()
    db = conninfo_to_dict(os.environ['DATABASE_URL'])
    if (os.getenv('ISO_AC11_DISPOSABLE') != '1' or db.get('dbname') != 'compliance_ai_test'
            or db.get('host') not in ('127.0.0.1','localhost')):
        raise RuntimeError('Only the disposable runner database is allowed')
    output = args.output.resolve()
    if not output.is_relative_to(ROOT / 'work'):
        raise RuntimeError('Keep trials under work/')
    output.mkdir(parents=True, exist_ok=False)
    from backend import teamwork
    from backend import ac11_api
    from fastapi.testclient import TestClient
    from backend.main import app
    from backend.database import get_connection

    # Existing startup/migrations, only inside the guarded throwaway database.
    with TestClient(app) as client:
        assert client.get('/api/health').status_code == 200
    with get_connection() as con:
        aid = con.execute('SELECT assessment_id FROM assessment_campaigns LIMIT 1').fetchone()[0]
    os.environ.update(ISO_AC11_TRANSPORT='MOCK_TEST_ONLY', ISO_AC11_MOCK_ASSESSMENTS=str(aid))
    ac11_api.initialize()
    proposer = teamwork.login(os.environ['INITIAL_ADMIN_USERNAME'], os.environ['INITIAL_ADMIN_PASSWORD'])
    assert proposer
    users = {'proposer': dict(username=os.environ['INITIAL_ADMIN_USERNAME'],
                             password=os.environ['INITIAL_ADMIN_PASSWORD'])}
    for role in ('approver','operator','verifier'):
        username='ac11_'+role
        password=secrets.token_urlsafe(26)
        user=teamwork.create_user(proposer['user'],username,'LAB thử '+role,password)
        users[role]=dict(username=username,password=password)
        with get_connection() as con:
            con.execute('INSERT INTO assessment_members VALUES(%s,%s) ON CONFLICT DO NOTHING',
                        (aid,user['user_id']))
            con.execute('INSERT INTO remediation_roles VALUES(%s,%s,%s)',
                        (aid,user['user_id'],'consultant' if role=='approver' else role))
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
    url=f'http://127.0.0.1:{port}'
    log=(output/'server.log').open('w',encoding='utf-8')
    process=subprocess.Popen([sys.executable,'-X','utf8','-m','uvicorn','backend.main:app',
                              '--host','127.0.0.1','--port',str(port),'--lifespan','off'],
                             cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,env=os.environ.copy())
    results={'protocol':'ac11-main-app-mock-v1','actual_lab_execution':False,'ac11_status':'BLOCKED',
             'started_at':datetime.now(timezone.utc).isoformat(),'passed':False,
             'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
             'local_diff':subprocess.check_output(['git','diff','--stat'],cwd=ROOT,text=True).strip()}
    tracked = subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],
                                      cwd=ROOT,text=True).splitlines()
    relevant = [name for name in tracked if name.startswith(('src/','backend/','frontend-react/src/',
                'scripts/','tests/','lab/')) and Path(ROOT/name).is_file()]
    import hashlib
    manifest = {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in relevant}
    (output/'source-sha256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    try:
        for _ in range(80):
            try:
                if httpx.get(url+'/api/health').status_code == 200: break
            except httpx.HTTPError: pass
            time.sleep(.25)
        else: raise RuntimeError('Disposable API unavailable')
        env=os.environ | {'ISO_AC11_TRIAL_URL':url,'ISO_AC11_TRIAL_ASSESSMENT':str(aid),
                          'ISO_AC11_TRIAL_USERS':json.dumps(users),
                          'ISO_AC11_TRIAL_OUTPUT':str(output),
                          'ISO_AC11_TRIAL_HEADED':'1' if args.headed else '0'}
        subprocess.run(['node',str(ROOT/'scripts/ac11_browser.cjs')],cwd=ROOT,env=env,check=True)
        observed=json.loads((output/'browser-result.json').read_text(encoding='utf-8'))
        exported=json.loads((output/'report.json').read_text(encoding='utf-8'))
        identifier=observed['id']
        with get_connection() as con:
            saved=con.execute('SELECT document FROM ac11_trials WHERE assessment_id=%s AND id=%s',
                              (aid,identifier)).fetchone()[0]
            assert saved==exported
            assert con.execute('SELECT COUNT(*) FROM remediation_records').fetchone()[0]==0
        assert all(engine_hash(e['payload'])==e['sha256'] for e in exported['evidence'])
        pdf='\n'.join(page.extract_text() for page in PdfReader(output/'report.pdf').pages)
        assert identifier in pdf and 'MOCK_TEST_ONLY' in pdf and 'ROLLED_BACK' in pdf
        book=load_workbook(BytesIO((output/'report.xlsx').read_bytes()))
        assert book['Actions']['E2'].value=='ROLLED_BACK'
        verification_sources=book['Verification']['K2'].value
        assert exported['evidence'][-1]['evidence_id'] not in verification_sources
        assert all(e['evidence_id'] in verification_sources for e in exported['evidence'][:2])
        snapshot=pdf.split('Nguồn đính lúc xác minh: ',1)[1].split('Nguồn viện dẫn khi xác minh đạt:',1)[0]
        assert exported['evidence'][-1]['evidence_id'] not in snapshot
        results.update(observed,passed=True,api_db_json_match=True,pdf_excel_readable=True,
                       source_hashes_valid=True,verification_snapshot_excludes_recovery=True,
                       assessment_id=str(aid))
        from html import escape
        links=''.join(f'<li><a href="{name}">{label}</a></li>' for name,label in (
            ('report.json','JSON gốc đã đối chiếu DB'),('report.pdf','Báo cáo PDF'),
            ('report.xlsx','Báo cáo Excel'),('verified.png','Màn hình xác minh thử'),
            ('restored.png','Màn hình phục hồi thử'),('result.json','Kết quả kiểm'),
            ('source-sha256.json','Hash source kể cả tệp mới')))
        (output/'index.html').write_text('<!doctype html><html lang="vi"><meta charset="utf-8">'
            '<title>AC11 · nghiệm thu transport giả</title><style>body{font:17px system-ui;'
            'max-width:1000px;margin:40px auto;line-height:1.6}pre{white-space:pre-wrap}</style>'
            '<h1>AC11 · MOCK_TEST_ONLY</h1><p>Không có kết nối/thay đổi Windows thật. '
            'Đề xuất → duyệt → thực thi đúng một lần → đo 900 → 300 giây → xác minh thử '
            '→ phục hồi về 900 giây. DB thử đã dọn; các tệp là bản lưu của cùng lượt. '
            'AC11 vẫn BLOCKED; checklist 11/15 PASS.</p><ul>'+links+'</ul><pre>'
            +escape(json.dumps(results,ensure_ascii=False,indent=2))+'</pre></html>',encoding='utf-8')
    finally:
        process.terminate()
        try: process.wait(timeout=15)
        except subprocess.TimeoutExpired: process.kill();process.wait()
        log.close()
        (output/'result.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')


def engine_hash(value):
    from compliance_ai.ac11 import digest
    return digest(value)


if __name__=='__main__': main()
