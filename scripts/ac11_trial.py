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


class TrialWindowsPort:
    """Injected synthetic port; composes the existing mock, never WinRM or credentials."""
    provenance = 'MOCK_TEST_ONLY'

    def __init__(self, current, snapshot):
        from compliance_ai.ac11 import MockTransport
        self.fault = snapshot.get('fault', 'ok')
        behavior = {'measurement_failure':'false_success','timeout':'timeout',
                    'recovery_failure':'recovery_failure'}.get(self.fault, 'ok')
        self.mock = MockTransport(current, behavior)
        self.prior_calls = snapshot.get('calls', [])
        self.plan = None

    def read_screen_lock(self, binding):
        from uuid import uuid4
        value = self.mock.read(binding)
        if self.fault in ('vm_id','checkpoint_id','user_sid','profile_id'):
            replacement = 'S-1-5-21-99-98-97-1002' if self.fault=='user_sid' else 'wrong-profile' if self.fault=='profile_id' else uuid4()
            value = value.model_copy(update={'binding':binding.model_copy(update={self.fault:replacement})})
        if self.fault=='checkpoint_missing': value=value.model_copy(update={'checkpoint_valid':False})
        return value

    def what_if(self, plan):
        from compliance_ai.ac11_windows import DryRun
        from compliance_ai.ac11 import digest
        self.plan=plan
        self.mock.calls.append('what_if')
        return DryRun(binding=plan.binding,plan_hash=digest(plan),script_sha256=
            'b'*64 if self.fault=='script_hash' else plan.script_sha256,
            what_if=True,changes_only_timeout=True,target_seconds=plan.target_seconds)

    def set_timeout(self, plan):
        self.plan=plan
        return self.mock.apply(plan)

    def restore_checkpoint(self, binding):
        # The current plan is set by factory, including requests after API restart.
        assert binding==self.plan.binding
        return self.mock.recover(self.plan)

    def snapshot(self):
        return dict(current=self.mock.current.model_dump(mode='json'),fault=self.fault,
                    calls=self.prior_calls+self.mock.calls)


def trial_factory(binding, initial, script_hash, snapshot):
    from compliance_ai.ac11 import Observation
    from compliance_ai.ac11_transports import Session
    from compliance_ai.ac11_windows import WindowsTransport
    port=TrialWindowsPort(Observation.model_validate(snapshot.get('current',initial.model_dump(mode='json'))),snapshot)
    # Recovery accepts the exact immutable plan through the adapter below, not a string checkpoint.
    class BoundWindowsTransport(WindowsTransport):
        def recover(self, plan):
            port.plan=plan
            return super().recover(plan)
    transport=BoundWindowsTransport(binding,script_hash,port=port,enabled=True)
    return Session(transport,port.snapshot,lambda:transport.events)


def application():
    db=conninfo_to_dict(os.environ['DATABASE_URL'])
    if (os.getenv('ISO_AC11_DISPOSABLE')!='1' or db.get('dbname')!='compliance_ai_test'
            or db.get('host') not in ('127.0.0.1','localhost')):
        raise RuntimeError('Test port bootstrap requires the disposable local database')
    from backend import ac11_api
    from backend.main import app
    ac11_api.TRANSPORTS.register_windows_test_port(trial_factory,isolated=True)
    return app


def prepare_error_cases(url, aid, users):
    """Server-owned fault fixtures, only in the throwaway database checked by main()."""
    from datetime import timedelta
    from uuid import uuid4
    from psycopg.types.json import Jsonb
    from backend.database import get_connection
    from compliance_ai import ac11 as core
    sessions={role:httpx.post(url+'/api/auth/login',json=credentials).json()
              for role,credentials in users.items()}
    base=url+f'/api/assessments/{aid}/ac11'
    def post(role,path,body):
        response=httpx.post(base+path,json=body,
            headers={'Authorization':'Bearer '+sessions[role]['access_token']},timeout=20)
        response.raise_for_status();return response.json()
    cases=[]
    scenarios=[('missing_approval','WAITING_APPROVAL'),('expired','APPROVED'),
        ('vm_id','BLOCKED'),('user_sid','BLOCKED'),('profile_id','BLOCKED'),
        ('checkpoint_id','BLOCKED'),('checkpoint_missing','BLOCKED'),('script_hash','BLOCKED'),
        ('timeout','UNKNOWN_OUTCOME'),('measurement_failure','REWORK'),
        ('recovery_failure','RECOVERY_FAILED'),('duplicate','WAITING_VERIFICATION')]
    for fault,expected in scenarios:
        doc=post('proposer','/plans',{'operator':sessions['operator']['user']['user_id'],
                                    'request_key':str(uuid4())})
        if fault!='missing_approval':
            doc=post('approver',f'/plans/{doc["id"]}/approve',{'expected_version':doc['version'],
                'plan_hash':doc['plan_hash'],'note':'DỮ LIỆU THỬ: duyệt kế hoạch cho ca lỗi có kiểm soát.'})
        # These fixtures are not reachable through any application request field.
        if fault=='expired':
            plan=core.Plan.model_validate(doc['plan'])
            before=plan.before.model_copy(update={'observed_at':datetime.now(timezone.utc)-timedelta(hours=1)})
            plan=plan.model_copy(update={'before':before,'expires_at':datetime.now(timezone.utc)-timedelta(minutes=30)})
            doc['plan']=plan.model_dump(mode='json');doc['plan_hash']=core.digest(plan)
            doc['approval'].update(plan_hash=doc['plan_hash'],expires_at=plan.expires_at.isoformat())
        else:doc['transport_snapshot']['fault']=fault
        doc['test_fixture_only']=True
        with get_connection() as con:
            con.execute('UPDATE ac11_trials SET document=%s WHERE assessment_id=%s AND id=%s',
                        (Jsonb(doc),aid,doc['id']))
        cases.append(dict(id=doc['id'],fault=fault,expected=expected))
    return cases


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
    os.environ.update(ISO_AC11_TRANSPORT='WINDOWS_PORT_TEST', ISO_AC11_MOCK_ASSESSMENTS=str(aid),
                      ISO_AC11_TEST_ASSESSMENTS=str(aid))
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
    process=subprocess.Popen([sys.executable,'-X','utf8','-m','uvicorn','scripts.ac11_trial:application','--factory',
                              '--host','127.0.0.1','--port',str(port),'--lifespan','off'],
                             cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,env=os.environ.copy())
    results={'protocol':'ac11-windows-port-integration-v2','actual_lab_execution':False,'ac11_status':'BLOCKED',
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
        cases=prepare_error_cases(url,aid,users)
        (output/'error-cases.json').write_text(json.dumps(cases,indent=2),encoding='utf-8')
        subprocess.run(['node',str(ROOT/'scripts/ac11_browser.cjs')],cwd=ROOT,
            env=env|{'ISO_AC11_TRIAL_CASES':json.dumps(cases)},check=True)
        observed=json.loads((output/'browser-result.json').read_text(encoding='utf-8'))
        exported=json.loads((output/'report.json').read_text(encoding='utf-8'))
        identifier=observed['id']
        with get_connection() as con:
            saved=con.execute('SELECT document FROM ac11_trials WHERE assessment_id=%s AND id=%s',
                              (aid,identifier)).fetchone()[0]
            assert saved==exported
            assert con.execute('SELECT COUNT(*) FROM remediation_records').fetchone()[0]==0
        assert all(engine_hash(e['payload'])==e['sha256'] for e in exported['evidence'])
        assert exported['transport_id']=='WINDOWS_PORT_TEST'
        ops=[event['operation'] for event in exported['transport_trace']]
        assert 'what_if' in ops and 'set_timeout' in ops and 'restore_checkpoint' in ops
        assert exported['transport_snapshot']['calls'].count('apply')==1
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
        matrix=json.loads((output/'error-matrix.json').read_text(encoding='utf-8'))
        assert len(matrix)==12 and all(row['passed'] for row in matrix)
        with get_connection() as con:
            for row in matrix:
                stored=con.execute('SELECT document FROM ac11_trials WHERE assessment_id=%s AND id=%s',
                                   (aid,row['id'])).fetchone()[0]
                assert stored['state']==row['state'] and stored['actual_lab_execution'] is False
        results['edge_error_cases_passed']=len(matrix)
        from html import escape
        links=''.join(f'<li><a href="{name}">{label}</a></li>' for name,label in (
            ('report.json','JSON gốc đã đối chiếu DB'),('report.pdf','Báo cáo PDF'),
            ('report.xlsx','Báo cáo Excel'),('verified.png','Màn hình xác minh thử'),
            ('restored.png','Màn hình phục hồi thử'),('result.json','Kết quả kiểm'),
            ('source-sha256.json','Hash source kể cả tệp mới')))
        links+='<li><a href="error-matrix.json">12 ca lỗi qua API/Edge/PostgreSQL</a></li>'
        matrix_rows=''.join('<tr><td>'+escape(row['fault'])+'</td><td>'+escape(row['state'])+
            '</td><td>'+str(row['apply_calls'])+'</td><td><a href="case-'+row['fault']+
            '.png">Mở ảnh</a></td></tr>' for row in matrix)
        (output/'index.html').write_text('<!doctype html><html lang="vi"><meta charset="utf-8">'
            '<title>AC11 · nghiệm thu transport giả</title><style>body{font:17px system-ui;'
            'max-width:1000px;margin:40px auto;line-height:1.6}pre{white-space:pre-wrap}</style>'
            '<h1>AC11 · WindowsTransport → WindowsPort giả · MOCK_TEST_ONLY</h1><p>Không có kết nối/thay đổi Windows thật. '
            'Đề xuất → duyệt → thực thi đúng một lần → đo 900 → 300 giây → xác minh thử '
            '→ phục hồi về 900 giây. DB thử đã dọn; các tệp là bản lưu của cùng lượt. '
            'AC11 vẫn BLOCKED; checklist 11/15 PASS. Ca hết hạn là fixture kỹ thuật '
            'trong DB thử, không phải quyết định hay thời hạn của người thật.</p><ul>'+links+'</ul>'
            '<table><tr><th>Ca lỗi</th><th>Trạng thái đã lưu</th><th>Lần apply</th><th>Edge</th></tr>'
            +matrix_rows+'</table><pre>'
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
