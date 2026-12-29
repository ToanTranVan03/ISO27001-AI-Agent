"""Real HTTP/browser writes against a disposable database, never the main campaign."""
import argparse
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from uuid import uuid4
from zoneinfo import ZoneInfo

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict,make_conninfo
import requests

ROOT=Path(__file__).resolve().parent


def qa_provider_failure_host(mode):
    """An opt-in connection failure for the disposable app, never the main provider."""
    if not mode:
        return None
    if mode != 'connection':
        raise ValueError('Unknown disposable provider fault')
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    return f'http://127.0.0.1:{port}'


def validate_database(name,source):
    import re
    if not re.fullmatch(r'iso_acceptance_[a-f0-9]{12}',name) or name==source:
        raise ValueError('Only a newly generated disposable acceptance database is allowed')


def prepare_regression_candidate(directory):
    """Artificial content variants for transport tests; never held-out data."""
    import shutil
    from agent_core import a8_assessment as a8
    from agent_core.a8_protocol import prepare
    root=directory/'candidate-regression-sources'
    shutil.copytree(a8.LAB/'raw/mixed',root/'mixed')
    for path in (root/'mixed').glob('*/*'):
        if not path.is_file() or path.name=='capture.json':continue
        if path.suffix=='.json':
            value=json.loads(path.read_text(encoding='utf-8'))
            if isinstance(value,dict):value['synthetic_test_record']='NOT INDEPENDENT DATA'
            path.write_text(json.dumps(value),encoding='utf-8')
        else:path.write_bytes(path.read_bytes()+b'\nSYNTHETIC TRANSPORT TEST ONLY: NOT INDEPENDENT DATA\n')
    plan=prepare('mixed','files','Synthetic integration test',
        'Modified known development fixture for API/worker transport only; never independent validation',raw_root=root)
    target=directory/'candidate-regression-plan.json'
    target.write_text(json.dumps(plan,ensure_ascii=False),encoding='utf-8')
    return target


def isolated_app():
    options=conninfo_to_dict(os.environ['DATABASE_URL'])
    validate_database(options['dbname'],os.environ['ISO_SOURCE_DBNAME'])
    directory=Path(os.environ['ISO_ISOLATED_DIRECTORY']).resolve()
    if not directory.is_relative_to((ROOT/'work').resolve()):raise ValueError('Test storage outside work/')
    from backend import a8_api
    from evidence_collectors import source_intake,control_packages
    a8_api.STORE=directory/'a8-study'
    source_intake.ORIGINALS=directory/'evidence-originals'
    control_packages.ROOT=directory/'evidence-packages'
    if os.environ.get('ISO_CLEAN_DEMO') == '1':
        model = os.environ.get('ISO_CLEAN_DEMO_MODEL')
        fault_host=qa_provider_failure_host(os.environ.get('ISO_QA_PROVIDER_FAILURE'))
        if fault_host:
            model=model or 'qwen2.5:7b'
        os.environ.update(OLLAMA_HOST=fault_host or 'http://127.0.0.1:11434', OLLAMA_MODEL=model or 'test-only')
        if not model:
            from agent_core import graph_builder
            graph_builder.ollama.Client = SmokeModel
        elif os.environ.get('ISO_RECORD_MATRIX')=='1':
            from agent_core import graph_builder
            from scripts.record_model_trace import recorder
            original_client=graph_builder.ollama.Client
            class RecordedClient(original_client):
                def __init__(self,**kwargs):
                    super().__init__(**kwargs,event_hooks={'response':[recorder(directory/'record-matrix-ollama.jsonl')]})
            graph_builder.ollama.Client=RecordedClient
    if os.environ.get('ISO_DEFENSE_ACCEPTANCE')=='1':
        from agent_core import graph_builder
        from scripts.record_model_trace import recorder
        original_client=graph_builder.ollama.Client
        class DefenseRecordedClient(original_client):
            def __init__(self,**kwargs):
                super().__init__(**kwargs,event_hooks={'response':[recorder(directory/'a88-ollama.jsonl')]})
        graph_builder.ollama.Client=DefenseRecordedClient
    if os.environ.get('ISO_TEST_A88_NOOP')=='1':
        from functools import partial
        from lab_a8 import software_update_demo
        software_update_demo.run_linux_demo=partial(software_update_demo.run_linux_demo,fixture_noop=True)
    from backend.main import app
    if os.environ.get('ISO_QA_OBSERVE')=='1':
        from scripts.qa_observation import install_observer
        install_observer(app,directory)
    return app


def serve():
    import uvicorn
    uvicorn.run(isolated_app(),host='127.0.0.1',port=int(os.environ['ISO_ISOLATED_PORT']),access_log=False)


class SmokeModel:
    """Fixture for transport tests. No model or professional judgment is measured."""

    def __init__(self, **kwargs):
        pass

    def chat(self, *, messages, **kwargs):
        content = messages[-1]['content']
        if content.startswith('{'):
            selector = json.loads(content)
            assert selector['control'] == 'A.6.1' or os.environ.get('ISO_RECORD_MATRIX')=='1'
            return {'message': {'content': json.dumps({
                'tool': selector['tools'][0] if os.environ.get('ISO_RECORD_MATRIX')=='1' else 'read_configuration'
                if 'read_configuration' in selector['tools'] else 'finish',
                'reason': 'MOCK_TEST_ONLY',
            })}}
        if os.environ.get('ISO_TEST_PAUSE_AGENT') == '1':
            time.sleep(90)
        packed = json.loads(content.split('Bằng chứng: ', 1)[1])
        evidence_ids = [item['evidence_id'] for item in packed]
        return {'message': {'content': json.dumps({
            'status': 'Insufficient Evidence', 'confidence': 0.0,
            'rationale': 'MOCK_TEST_ONLY · Hồ sơ mô phỏng chưa đủ căn cứ thẩm định.',
            'evidence_ids': evidence_ids,
        }, ensure_ascii=False)}}


def stop_backend(child):
    if child is None or child.poll() is not None:return
    if os.name=='nt':subprocess.run(['taskkill','/PID',str(child.pid),'/T','/F'],capture_output=True,timeout=15)
    else:child.terminate()
    try:child.wait(timeout=10)
    except subprocess.TimeoutExpired:child.kill();child.wait(timeout=10)


def verify_job_retry(env, restart, directory):
    """Interrupt a running graph on the isolated API, then race two retry requests."""
    validate_database(env['ISO_ISOLATED_DBNAME'], env['ISO_SOURCE_DBNAME'])
    base = env['UI_BASE_URL']
    with requests.Session() as session:
        def call(method, path, **kwargs):
            response = session.request(method, base + path, timeout=15, **kwargs)
            response.raise_for_status()
            return response.json()

        login = call('POST', '/api/auth/login', json={
            'username': 'release_admin', 'password': env['INITIAL_ADMIN_PASSWORD'],
        })
        session.headers['Authorization'] = 'Bearer ' + login['access_token']
        aid = call('GET', '/api/assessments')[0]['assessment_id']
        control = 'A.6.1'
        campaign = f'/api/assessments/{aid}'
        scope = f'{campaign}/enterprise/scope56'
        type_name = next(row for row in call('GET', scope)['controls']
                         if row['control_id'] == control)['expected_evidence_types'][0]

        def upload(filename, raw):
            result = call('POST', f'{scope}/controls/{control}/sources/upload',
                          data={'evidence_type': type_name, 'origin': 'SYNTHETIC retry fixture'},
                          files={'file': (filename, raw.encode(), 'text/plain')})
            assert result['original_sha256'] == sha256(raw.encode()).hexdigest()
            return result['evidence_id']

        source_before = upload('before.txt', 'Synthetic ABC record before the interrupted evaluation.')
        env['ISO_TEST_PAUSE_AGENT'] = '1'
        restart()
        old = call('POST', f'{campaign}/controls/{control}/run?evidence_only=true')['job_id']
        assert call('GET', f'/api/jobs/{old}')['status'] == 'RUNNING'
        running_reload_verified=False
        if env.get('ISO_QA_RELOAD_RUNNING')=='1':
            runner=ROOT/'frontend-react/node_modules/@playwright/test/cli.js'
            with (directory/'running-reload-browser.log').open('w',encoding='utf-8') as log:
                subprocess.run(['node',str(runner),'test','tests/live-running-reload.spec.js',
                    '--workers=1','--reporter=list','--output',str(directory/'running-reload-browser')],
                    cwd=ROOT/'frontend-react',check=True,timeout=60,stdout=log,stderr=subprocess.STDOUT,
                    env=env|{'ISO_RETRY_OLD_JOB':old,'ISO_RETRY_ASSESSMENT':aid})
            assert call('GET',f'/api/jobs/{old}')['status']=='RUNNING'
            running_reload_verified=True
        env.pop('ISO_TEST_PAUSE_AGENT')
        restart()
        previous = call('GET', f'/api/jobs/{old}')
        assert previous['status'] == 'INTERRUPTED' and previous['can_retry']
        assert previous['error_message'] == 'API restarted during evaluation'
        source_after = upload('after.txt', 'Synthetic ABC follow-up record added after the API restart.')
        assert source_after not in {row['evidence_id'] for row in previous['input_sources']}
        path = f'/api/jobs/{old}/retry'

        def retry():
            result = requests.post(base + path, headers=dict(session.headers), timeout=15)
            assert result.status_code == 202, result.text
            return result.json()['job_id']

        with ThreadPoolExecutor(max_workers=2) as pool:
            first, second = pool.submit(retry), pool.submit(retry)
            new = first.result()
            assert second.result() == new and new != old
        for _ in range(80):
            current = call('GET', f'/api/jobs/{new}')
            if current['status'] != 'RUNNING':
                break
            time.sleep(0.25)
        assert current['status'] == 'SUCCEEDED', current
        assert current['retried_from'] == old
        report = call('GET', f'/api/jobs/{new}/report')
        assert {source_before, source_after} <= set(report['evidence_ids'])
        assert source_after in {row['evidence_id'] for row in report['input_sources']}
        assert call('GET', f'/api/jobs/{old}') == previous and retry() == new
        with psycopg.connect(env['DATABASE_URL']) as con:
            assert con.execute('SELECT count(*) FROM evaluations WHERE agent_job_id=%s', (new,)).fetchone() == (1,)
            assert con.execute('SELECT count(*) FROM agent_jobs WHERE retried_from=%s', (old,)).fetchone() == (1,)
            progress = con.execute('SELECT active_job_id FROM control_progress WHERE assessment_id=%s AND control_id=%s',
                                   (aid, control)).fetchone()
            assert progress == (None,)
        runner = ROOT/'frontend-react/node_modules/@playwright/test/cli.js'
        with (directory/'retry-browser.log').open('w', encoding='utf-8') as log:
            subprocess.run(
                ['node', str(runner), 'test', 'tests/live-job-retry.spec.js',
                 '--workers=1', '--reporter=list', '--output', str(directory/'retry-browser')],
                cwd=ROOT/'frontend-react', check=True, timeout=90, stdout=log,
                stderr=subprocess.STDOUT, env=env | {
                    'ISO_RETRY_OLD_JOB': old, 'ISO_RETRY_NEW_JOB': new,
                    'ISO_RETRY_ASSESSMENT': aid, 'ISO_RETRY_NEW_SOURCE': source_after,
                },
            )
        return {'interrupted': previous, 'retry_report': report, 'added_source': source_after,
                'duplicate_requests_same_job': True, 'one_persisted_evaluation': True,
                'control_unlocked': True, 'browser_history_verified': True,
                'running_reload_verified':running_reload_verified}


def verify_handover_database(env, directory):
    proof = json.loads((directory/'handover.json').read_text(encoding='utf-8'))
    with psycopg.connect(env['DATABASE_URL']) as con:
        row = con.execute('''SELECT version,document FROM employee_workflow_requests
                             WHERE assessment_id=%s AND request_id=%s''',
                          (proof['assessment_id'], proof['request_id'])).fetchone()
        assert row and row[0] == proof['request_version'] and row[1] == proof['request_document']
        assert row[1]['state'] == 'REVIEWED' and row[1]['target_id'] == 'DEVICE-001'
        assert con.execute('''SELECT sha256_hash FROM evidence WHERE assessment_id=%s
                              AND control_id='A.6.5' AND evidence_id=%s''',
                           (proof['assessment_id'], proof['source_id'])).fetchone() == (proof['source_sha256'],)
        finding = con.execute('''SELECT document FROM remediation_records WHERE
                                 assessment_id=%s AND record_id=%s''',
                              (proof['assessment_id'], proof['finding_id'])).fetchone()
        assert finding and finding[0] == proof['finding_document']
    return {key: value for key, value in proof.items() if not key.endswith('_document')} | {
        'postgres_matches_browser': True, 'fictional_data': True, 'database_retained': False,
    }


def verify_restart(env,restart):
    """Interrupt actual workers in the disposable server, then inspect recovery."""
    validate_database(env['ISO_ISOLATED_DBNAME'],env['ISO_SOURCE_DBNAME'])
    session=requests.Session();base=env['UI_BASE_URL']
    def call(method,path,body=None):
        r=session.request(method,base+path,json=body,timeout=15);r.raise_for_status();return r.json()
    login=call('POST','/api/auth/login',{'username':'release_admin','password':env['INITIAL_ADMIN_PASSWORD']})
    session.headers['Authorization']='Bearer '+login['access_token']
    try:
        aid=call('GET','/api/assessments')[0]['assessment_id'];prefix=f'/api/assessments/{aid}'
        scope=call('GET',prefix+'/enterprise/scope56')
        previous={c['control_id']:c['latest_evaluation_id'] for c in scope['controls']}
        finished=[(r['run_id'],r['state']) for r in call('GET',prefix+'/a8/runs')]
        batch=call('POST',prefix+'/enterprise/shared-work/batches',{'limit':1,'force':True})
        if batch['action']!='started':raise AssertionError('Expected a new disposable batch')
        active=None
        for _ in range(80):
            current=call('GET',prefix+'/progress')
            active=next((c for c in current['controls'] if c['workflow_status']=='RUNNING'),None)
            if active:break
            time.sleep(.1)
        if active is None:raise AssertionError('Worker never entered RUNNING before interruption')
        job_id=active['active_job_id'];cid=active['control_id']
        plan=json.loads(Path(env['ISO_ISOLATED_CANDIDATE_PATH']).read_text(encoding='utf-8'))
        candidate=call('POST',prefix+'/a8/candidate-runs',{'plan':plan,'mode':'llm'})
        if candidate['state']!='running':raise AssertionError('Candidate did not persist its initial state')
        restart()
        job=call('GET','/api/jobs/'+job_id)
        batches=call('GET',prefix+'/enterprise/shared-work/batches')['items']
        recovered=next(b for b in batches if b['batch_id']==batch['batch_id'])
        after=call('GET',prefix+'/enterprise/scope56');control=next(c for c in after['controls'] if c['control_id']==cid)
        interrupted=call('GET',prefix+'/a8/runs/'+candidate['run_id'])
        assert job['status']=='INTERRUPTED',job
        assert recovered['status']=='INTERRUPTED',recovered
        progress=call('GET',prefix+'/progress')
        recovered_progress=next(c for c in progress['controls'] if c['control_id']==cid)
        assert control['workflow_status']=='FAILED' and recovered_progress['active_job_id'] is None
        assert control['latest_evaluation_id']==previous[cid],'Interrupted job must not replace prior evaluation'
        assert interrupted['state']=='failed' and 'interrupted' in interrupted['error']
        assert interrupted['protocol']['snapshot']['sha256']==plan['snapshot']['sha256']
        states={r['run_id']:r['state'] for r in call('GET',prefix+'/a8/runs')}
        assert all(states[rid]==state for rid,state in finished),'Prior completed runs must survive restart'
        assert after['soa']['approval']=='DRAFT_NOT_APPROVED'
        return dict(test_data_only=True,control_id=cid,job_id=job_id,job_status=job['status'],
            batch_id=batch['batch_id'],batch_status=recovered['status'],control_unlocked=True,
            prior_evaluation_preserved=True,candidate_run_id=candidate['run_id'],candidate_state=interrupted['state'],
            sealed_snapshot_preserved=True,previous_runs_preserved=True)
    finally:
        try:session.post(base+'/api/auth/logout',timeout=5)
        except requests.RequestException:pass
        session.close()


def archived_a88_baseline():
    """Read the frozen historical input shipped with source, not private operational DB rows."""
    import base64
    from scripts.verify_defense_archives import _ArchiveExtractor, verify_defense_archives
    from evidence_collectors.a88_live_reads import ASSESSMENT
    from evidence_collectors.source_intake import prepare
    if not verify_defense_archives()['passed']:
        raise ValueError('Defense archive integrity verification failed')
    parser = _ArchiveExtractor()
    parser.feed((ROOT/'docs/defense/a88-react-archive.html').read_text(encoding='utf8'))
    item = json.loads(parser.payload)['a88-frozen-initial-source-1.json']
    raw = base64.b64decode(item['base64'], validate=True)
    if sha256(raw).hexdigest() != item['sha256']:
        raise ValueError('Frozen baseline hash mismatch')
    source = prepare(ASSESSMENT, 'A.8.8', 'historical-container-baseline.json', raw,
                     'EVID_TECH_VULN_CONFIG', 'Historical lab input; simulated advisory; not a new measurement')
    source['is_synthetic'] = True
    source['evidence_origin'] = 'CONTROL_RECORD_SYNTHETIC'
    return source, raw


def seed_a88_react(source_connection, isolated_url, directory):
    from evidence_collectors.a88_live_reads import ASSESSMENT
    source, raw = archived_a88_baseline()
    with psycopg.connect(isolated_url) as con, con.cursor() as cur:
        cur.execute('INSERT INTO assessment_campaigns(assessment_id,name) VALUES (%s,%s)',
                    (ASSESSMENT,'A.8.8 · nghiệm thu ReAct cô lập'))
        cur.execute("""INSERT INTO assessment_members(assessment_id,user_id)
                       SELECT %s,user_id FROM team_users WHERE username='release_admin'""",(ASSESSMENT,))
        cur.execute("""INSERT INTO control_progress(assessment_id,control_id)
                       SELECT %s,control_id FROM controls""",(ASSESSMENT,))
        cur.execute("""INSERT INTO evidence(evidence_id,assessment_id,control_id,evidence_type,
                       source,extracted_text,sha256_hash,is_sample,is_synthetic,evidence_origin)
                       VALUES (%s,%s,'A.8.8',%s,%s,%s,%s,false,%s,%s)""",
                    (source['evidence_id'],ASSESSMENT,source['evidence_type'],source['source'],
                     source['extracted_text'],source['sha256_hash'],source['is_synthetic'],source['evidence_origin']))
    archive=directory/'evidence-originals'/ASSESSMENT
    archive.mkdir(parents=True,exist_ok=True)
    (archive/(source['sha256_hash']+'.bin')).write_bytes(raw)


def prepare_a88_handoff_accounts(env):
    from backend.teamwork import hash_password
    from evidence_collectors.a88_live_reads import ASSESSMENT

    accounts = {'release_admin': env['INITIAL_ADMIN_PASSWORD']}
    with psycopg.connect(env['DATABASE_URL']) as con, con.cursor() as cur:
        for role in ('operator', 'verifier'):
            username = f'a88_{role}'
            password = secrets.token_urlsafe(24)
            user_id = uuid4()
            accounts[username] = password
            cur.execute("""INSERT INTO team_users(user_id,username,password_hash,display_name,role)
                VALUES (%s,%s,%s,%s,'assessor')""",
                (user_id, username, hash_password(password), f'ABC Lab - {role}'))
            cur.execute('INSERT INTO assessment_members VALUES(%s,%s)', (ASSESSMENT, user_id))
            cur.execute('INSERT INTO remediation_roles VALUES(%s,%s,%s)', (ASSESSMENT, user_id, role))
    return accounts


def seal_a88_handoff_access(path, accounts):
    encrypted = subprocess.check_output([
        'powershell.exe', '-NoProfile', '-NonInteractive', '-Command',
        '[Console]::In.ReadToEnd() | ConvertTo-SecureString -AsPlainText -Force | ConvertFrom-SecureString',
    ], input=json.dumps(accounts), text=True, timeout=15)
    if not encrypted.strip() or not all(c in '0123456789abcdefABCDEF' for c in encrypted.strip()):
        raise ValueError('The local Windows account vault did not return a valid record.')
    with path.open('x', encoding='ascii') as stream:
        stream.write(encrypted.strip())


def resume_training_handoff(path):
    """Reopen a retained synthetic interview without reseeding or model calls."""
    from urllib.parse import parse_qs, urlsplit
    from uuid import UUID
    path = Path(path).resolve()
    root = (ROOT/'work').resolve()
    if not path.is_relative_to(root):
        raise ValueError('Retained receipts must be stored in work/')
    receipt = json.loads(path.read_text(encoding='utf-8'))
    retained = receipt.get('retained_training', {})
    if not (receipt.get('passed') is True and receipt.get('test_data_only') is True
            and receipt.get('database_dropped') is False and retained):
        raise ValueError('Receipt must describe a successful retained synthetic training run')
    source = conninfo_to_dict(os.environ['DATABASE_URL'])
    if source.get('host') not in ('localhost','127.0.0.1','::1'):
        raise ValueError('Local PostgreSQL only')
    name = receipt['database']
    validate_database(name, source['dbname'])
    directory = root/name
    port = retained.get('port')
    url = urlsplit(retained.get('url',''))
    if (type(port) is not int or not 1024 <= port <= 65535
            or url.scheme != 'http' or url.hostname != '127.0.0.1' or url.port != port
            or not directory.is_dir()):
        raise ValueError('Invalid retained training storage, port or URL')
    query = parse_qs(url.fragment)
    aid = UUID(query['assessment'][0]);rid = UUID(query['employeeRequest'][0])
    database_url = make_conninfo(**{**source,'dbname':name})
    with psycopg.connect(database_url, options='-c default_transaction_read_only=on') as con:
        row = con.execute('SELECT document FROM employee_workflow_requests WHERE assessment_id=%s AND request_id=%s',
                          (aid,rid)).fetchone()
        if not row or row[0].get('kind') != 'training' or row[0].get('guided_training') is not True:
            raise ValueError('Retained training identity does not match the receipt')
    os.environ.update(DATABASE_URL=database_url, ISO_SOURCE_DBNAME=source['dbname'],
        ISO_ISOLATED_DIRECTORY=str(directory), ISO_ISOLATED_PORT=str(port),
        ISO_TRAINING_SEMANTIC_MODEL='', ISO_A88_REACT_LIVE_READS='0',
        ISO_A819_REACT_LIVE_READS='0', ISO_MFA_DEMO_ENABLED='0', ISO_CLEAN_DEMO='0')
    serve()
    return 0


def resume_record_handoff(path):
    """Serve retained source reports without recreating data or running a model."""
    from urllib.parse import parse_qs,urlsplit
    from uuid import UUID
    path=Path(path).resolve();root=(ROOT/'work').resolve()
    if not path.is_relative_to(root):raise ValueError('Retained receipts must be stored in work/')
    receipt=json.loads(path.read_text(encoding='utf-8'));retained=receipt.get('retained_record_matrix') or {}
    if not (receipt.get('passed') is True and receipt.get('test_data_only') is True and receipt.get('database_dropped') is False and retained):
        raise ValueError('Successful retained synthetic source receipt required')
    source=conninfo_to_dict(os.environ['DATABASE_URL'])
    if source.get('host') not in ('localhost','127.0.0.1','::1'):raise ValueError('Local PostgreSQL only')
    name=receipt['database'];validate_database(name,source['dbname']);directory=root/name
    port=retained['port'];url=urlsplit(retained['url'])
    if type(port) is not int or not 1024<=port<=65535 or url.scheme!='http' or url.hostname!='127.0.0.1' or url.port!=port or not directory.is_dir():raise ValueError('Invalid retained port/storage')
    query=parse_qs(url.fragment);aid=str(UUID(query['assessment'][0]));jid=str(UUID(query['job'][0]));cid=query['control'][0]
    database_url=make_conninfo(**{**source,'dbname':name})
    with psycopg.connect(database_url,options='-c default_transaction_read_only=on') as con:
        row=con.execute('SELECT 1 FROM agent_jobs WHERE job_id=%s AND assessment_id=%s AND control_id=%s AND status=%s',(jid,aid,cid,'SUCCEEDED')).fetchone()
        if not row:raise ValueError('Retained report identity mismatch')
        if con.execute("SELECT COUNT(*) FROM agent_jobs WHERE status='RUNNING'").fetchone()[0]:raise ValueError('Do not restart while a retained lab job is running')
    os.environ.update(DATABASE_URL=database_url,ISO_SOURCE_DBNAME=source['dbname'],ISO_ISOLATED_DIRECTORY=str(directory),
        ISO_ISOLATED_PORT=str(port),ISO_ISOLATED_TEST='1',ISO_CLEAN_DEMO='0',ISO_A88_REACT_LIVE_READS='0',
        ISO_A819_REACT_LIVE_READS='0',ISO_MFA_DEMO_ENABLED='0',OLLAMA_MODEL='qwen2.5:7b',OLLAMA_HOST='http://127.0.0.1:11434',
        INITIAL_ADMIN_USERNAME='release_admin',INITIAL_ADMIN_PASSWORD=secrets.token_urlsafe(24))
    serve();return 0


def resume_a88_handoff(path, port_override=None):
    path = Path(path).resolve()
    root = (ROOT/'work').resolve()
    if not path.is_relative_to(root):
        raise ValueError('Retained receipts must be stored in work/')
    receipt = json.loads(path.read_text(encoding='utf-8'))
    if not (receipt.get('test_data_only') and receipt.get('retained_a88_draft') and receipt.get('passed')):
        raise ValueError('Receipt does not describe a retained A.8.8 draft')
    source = conninfo_to_dict(os.environ['DATABASE_URL'])
    if source.get('host') not in ('localhost', '127.0.0.1', '::1'):
        raise ValueError('Local PostgreSQL only')
    name = receipt['database']
    validate_database(name, source['dbname'])
    directory = root/name
    port = port_override if port_override is not None else receipt['retained_a88_draft']['port']
    if type(port) is not int or not 1024 <= port <= 65535 or not directory.is_dir():
        raise ValueError('Retained storage or port is invalid')
    # Never terminate another service to reopen a retained disposable database.
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', port))
    database_url = make_conninfo(**{**source, 'dbname':name})
    with psycopg.connect(database_url, options='-c default_transaction_read_only=on') as con:
        draft = receipt['retained_a88_draft']
        exists = con.execute("""SELECT 1 FROM remediation_records
            WHERE assessment_id=%s AND record_id=%s AND document->'react_run'->>'job_id'=%s""",
            (draft['assessment_id'], draft['finding_id'], draft['job_id'])).fetchone()
        if not exists:
            raise ValueError('Retained draft identity does not match the receipt')
    os.environ.update(DATABASE_URL=database_url, ISO_SOURCE_DBNAME=source['dbname'],
        ISO_ISOLATED_DIRECTORY=str(directory), ISO_ISOLATED_PORT=str(port),
        ISO_ISOLATED_TEST='1', ISO_CLEAN_DEMO='0', ISO_DEFENSE_ACCEPTANCE='0',
        ISO_MFA_DEMO_ENABLED='1', ISO_A88_REACT_LIVE_READS='1', ISO_A819_REACT_LIVE_READS='0',
        ISO_TEST_A88_NOOP='0', OLLAMA_MODEL='qwen2.5:7b', OLLAMA_HOST='http://127.0.0.1:11434')
    serve()
    return 0


def seed_a819_react(isolated_url, directory):
    import json
    from evidence_collectors.a819_live_reads import ASSESSMENT, POLICY
    from evidence_collectors.source_intake import prepare

    raw = json.dumps(POLICY, sort_keys=True).encode()
    source = prepare(ASSESSMENT, 'A.8.19', 'a819-lab-policy.json', raw,
                     'EVID_DOC_POLICY', 'Locked Debian lab package catalogue')
    with psycopg.connect(isolated_url) as con, con.cursor() as cur:
        cur.execute('INSERT INTO assessment_campaigns(assessment_id,name) VALUES (%s,%s)',
                    (ASSESSMENT, 'A.8.19 - isolated Debian ReAct acceptance'))
        cur.execute("""INSERT INTO assessment_members(assessment_id,user_id)
                       SELECT %s,user_id FROM team_users WHERE username='release_admin'""", (ASSESSMENT,))
        cur.execute("""INSERT INTO control_progress(assessment_id,control_id)
                       SELECT %s,control_id FROM controls""", (ASSESSMENT,))
        cur.execute("""INSERT INTO evidence(evidence_id,assessment_id,control_id,evidence_type,
                       source,extracted_text,sha256_hash,is_sample,is_synthetic)
                       VALUES (%s,%s,'A.8.19',%s,%s,%s,%s,false,false)""",
                    (source['evidence_id'], ASSESSMENT, source['evidence_type'], source['source'],
                     source['extracted_text'], source['sha256_hash']))
    archive = directory / 'evidence-originals' / ASSESSMENT
    archive.mkdir(parents=True, exist_ok=True)
    (archive / (source['sha256_hash'] + '.bin')).write_bytes(raw)


def main():
    from dotenv import load_dotenv
    load_dotenv(ROOT/'.env')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute',action='store_true',help='Create, test and drop only a disposable database')
    parser.add_argument('--output')
    parser.add_argument('--artifact-dir', type=Path)
    parser.add_argument('--clean-demo', action='store_true', help='Run the browser smoke with generated sources')
    parser.add_argument('--record-matrix',action='store_true',help='Exercise 56 structured record profiles through the normal API on a disposable DB')
    parser.add_argument('--keep-record-matrix',action='store_true',help='Keep the successful loopback record-matrix trial; Windows DPAPI only')
    parser.add_argument('--a88-action-benchmark', action='store_true', help='Measure approved sample updates in disposable Linux targets')
    parser.add_argument('--verify-job-retry', action='store_true')
    parser.add_argument('--defense-demo',action='store_true',help='Exercise the real A.8.8 remediation lifecycle with synthetic lab roles')
    parser.add_argument('--defense-port',type=int,help='Fixed loopback port for the disposable defense demo only')
    parser.add_argument('--keep-a88-draft',action='store_true',help='Keep the successful isolated A.8.8 draft and local server for professional approval')
    parser.add_argument('--resume-training',help='Reopen a retained synthetic interview without recreating data')
    parser.add_argument('--resume-record-matrix',help='Reopen retained source reports without reseeding or model calls')
    parser.add_argument('--resume-a88-draft',help='Serve a retained A.8.8 draft using its isolated receipt from work/')
    parser.add_argument('--resume-port',type=int,help='Explicit loopback port for reopening a retained A.8.8 demo; never replaces another service')
    parser.add_argument('--headed',action='store_true',help='Show the Playwright browser during acceptance')
    parser.add_argument('--three-control-soa',action='store_true',help='Verify three archived lab controls through the isolated SoA UI')
    parser.add_argument('--a813-soa-revalidation',action='store_true',help='Verify a stale and renewed A.8.13 review through the isolated SoA UI')
    parser.add_argument('--keep-a813-soa',action='store_true',help='Keep the verified loopback A.8.13 demo and its disposable database')
    parser.add_argument('--a815-soa-report',type=Path,help='Verify A.8.15 SoA using a local Docker logging report')
    parser.add_argument('--keep-a815-soa',action='store_true',help='Keep the verified loopback A.8.15 demo and its disposable database')
    parser.add_argument('--a819-soa-bundle',type=Path,help='Verify A.8.19 SoA from a matching Debian inventory, catalog, access probes and report')
    parser.add_argument('--keep-a819-soa',action='store_true',help='Keep the verified loopback A.8.19 demo and its disposable database')
    parser.add_argument('--verify-a819-catalog',action='store_true',help='Run the A.8.19 application with the expired and restrictive catalogs on separate campaigns')
    parser.add_argument('--a88-react-only',action='store_true',help='Run the isolated ReAct assessment and download its report')
    parser.add_argument('--a88-react-remediation',action='store_true',help='Also link the A.8.8 report to a draft on an isolated database')
    parser.add_argument('--a819-react-only',action='store_true',help='Run isolated Debian package ReAct assessment')
    parser.add_argument('--handover-only',action='store_true',help='Run the employee and asset handover scenario only')
    parser.add_argument('--training',action='store_true',help='Run the employee interview, training and retest in React')
    parser.add_argument('--training-topics',choices=('basic','adversarial'),help='Run the locked ten-topic research bank with bounded employee follow-ups')
    parser.add_argument('--keep-training',action='store_true',help='Keep the loopback training demo and its disposable database')
    parser.add_argument('--blind-handoff-only',action='store_true',help='Verify the four sealed cases with real isolated accounts')
    parser.add_argument('--remediation-only',action='store_true',help='Run only the remediation browser scenario')
    parser.add_argument('--extended',action='store_true',help='Also exercise real Ollama batch and candidate worker on disposable data')
    parser.add_argument('--candidate-engine',choices=('rules','llm'),default='rules')
    parser.add_argument('--verify-restart',action='store_true',help='Restart only the disposable backend while workers run')
    parser.add_argument('--remediation',action='store_true',help='Exercise corrective action lifecycle on disposable records')
    parser.add_argument('--governance',action='store_true',help='Also verify risk/requirements/inbox on disposable records')
    parser.add_argument('--clients',action='store_true',help='Also verify client isolation and real UI on disposable records')
    parser.add_argument('--employee-workflows',action='store_true',help='Verify employee participation on disposable clients')
    args=parser.parse_args()
    if args.record_matrix and not args.clean_demo:parser.error('--record-matrix requires --clean-demo')
    if args.keep_record_matrix and (not args.record_matrix or not args.artifact_dir or os.name!='nt'):
        parser.error('--keep-record-matrix requires --record-matrix, --artifact-dir and Windows')
    if args.keep_record_matrix and (not Path(args.output or '').resolve().is_relative_to((ROOT/'work').resolve()) or not args.artifact_dir.resolve().is_relative_to((ROOT/'work').resolve())):
        parser.error('Retained record-matrix artifacts must stay under work/')
    if args.resume_training:
        return resume_training_handoff(args.resume_training)
    if args.resume_record_matrix:
        return resume_record_handoff(args.resume_record_matrix)
    if args.resume_port is not None and not args.resume_a88_draft:
        parser.error('--resume-port requires --resume-a88-draft')
    if args.resume_a88_draft:
        return resume_a88_handoff(args.resume_a88_draft,args.resume_port)
    if not args.output:
        parser.error('--output is required')
    if args.defense_demo and not args.a88_react_remediation:
        parser.error('--defense-demo requires --a88-react-remediation')
    if args.defense_port is not None and (not args.defense_demo or not 1024 <= args.defense_port <= 65535):
        parser.error('--defense-port requires --defense-demo and a port from 1024 to 65535')
    if args.keep_a88_draft and (not args.a88_react_remediation or os.name!='nt'):
        parser.error('--keep-a88-draft requires --a88-react-remediation and Windows DPAPI')
    if args.a88_react_remediation and not args.a88_react_only:
        parser.error('--a88-react-remediation requires --a88-react-only')
    if args.blind_handoff_only and not os.environ.get('ISO_A8_HANDOFF_DIR'):
        parser.error('Set ISO_A8_HANDOFF_DIR to the sealed source and engine result directory')
    if args.governance and not args.remediation:parser.error('Use --remediation with --governance')
    if args.clients and not args.governance:parser.error('Use --remediation --governance with --clients')
    if args.employee_workflows and not args.clients:parser.error('Use --clients with --employee-workflows')
    if args.handover_only and not args.employee_workflows:parser.error('--handover-only requires --employee-workflows')
    if args.keep_training and (not args.training or os.name!='nt' or not args.artifact_dir):
        parser.error('--keep-training requires --training, --artifact-dir and Windows')
    if args.training_topics and not args.training:
        parser.error('--training-topics requires --training')
    if args.keep_a813_soa and (not args.a813_soa_revalidation or os.name!='nt' or not args.artifact_dir):
        parser.error('--keep-a813-soa requires --a813-soa-revalidation, --artifact-dir and Windows')
    if args.keep_a815_soa and (not args.a815_soa_report or os.name!='nt' or not args.artifact_dir):
        parser.error('--keep-a815-soa requires --a815-soa-report, --artifact-dir and Windows')
    if args.keep_a819_soa and (not args.a819_soa_bundle or os.name!='nt' or not args.artifact_dir):
        parser.error('--keep-a819-soa requires --a819-soa-bundle, --artifact-dir and Windows')
    if args.verify_a819_catalog and not args.a819_soa_bundle:
        parser.error('--verify-a819-catalog requires --a819-soa-bundle')
    if args.a819_soa_bundle:
        bundle=args.a819_soa_bundle.resolve()
        if not bundle.is_relative_to(ROOT/'work') or not all(
                (bundle/file).is_file() for file in ('report.json','lab-catalog.json','package-inventory.json','write-probes.json')):
            parser.error('--a819-soa-bundle requires the four original Docker lab files under work/')
        if any((args.a813_soa_revalidation,args.a815_soa_report,args.three_control_soa,args.training,args.clean_demo,
                args.a88_action_benchmark,args.a88_react_only,args.a819_react_only,args.remediation,args.extended,
                args.blind_handoff_only)):
            parser.error('--a819-soa-bundle is a standalone scenario')
    if args.a815_soa_report and (
        not args.a815_soa_report.is_file() or not args.a815_soa_report.resolve().is_relative_to(ROOT/'work')
    ):
        parser.error('--a815-soa-report requires an existing local report under work/')
    if args.a815_soa_report and any((args.a813_soa_revalidation,args.three_control_soa,args.training,args.clean_demo,
                                     args.a88_action_benchmark,args.a88_react_only,args.a819_react_only,
                                     args.remediation,args.extended,args.blind_handoff_only)):
        parser.error('--a815-soa-report is a standalone scenario')
    if args.training and any((args.a88_action_benchmark,args.a88_react_only,args.a819_react_only,args.clean_demo,
                              args.three_control_soa,args.a813_soa_revalidation,args.blind_handoff_only,
                              args.remediation,args.extended,args.handover_only)):
        parser.error('--training is a standalone scenario')
    if args.remediation_only and not args.remediation:parser.error('--remediation-only requires --remediation')
    if not args.execute:parser.error('--execute is required')
    if args.a88_action_benchmark and (args.clean_demo or args.extended or args.remediation or
            args.keep_a88_draft or args.a88_react_only or args.a819_react_only or args.three_control_soa or
            args.a813_soa_revalidation or args.blind_handoff_only):
        parser.error('--a88-action-benchmark is a standalone scenario')
    if args.verify_job_retry and not args.clean_demo:parser.error('--verify-job-retry requires --clean-demo')
    if not args.extended and (args.candidate_engine!='rules' or args.verify_restart):parser.error('Use --extended for candidate engine/restart verification')
    output=Path(args.output)
    if (args.keep_a88_draft or args.keep_training or args.keep_a813_soa or args.keep_a815_soa or args.keep_a819_soa) and not output.resolve().is_relative_to((ROOT/'work').resolve()):
        parser.error('Store the retained draft receipt under work/')
    if (args.keep_a813_soa or args.keep_a815_soa or args.keep_a819_soa) and not args.artifact_dir.resolve().is_relative_to((ROOT/'work').resolve()):
        parser.error('Store the retained lab SoA exports under work/')
    if output.exists():parser.error('Output exists; preserve prior reports')
    source=conninfo_to_dict(os.environ['DATABASE_URL'])
    if source.get('host') not in ('localhost','127.0.0.1','::1'):parser.error('Local PostgreSQL only')
    name='iso_acceptance_'+uuid4().hex[:12];validate_database(name,source['dbname'])
    directory=ROOT/'work'/name;directory.mkdir(parents=True,exist_ok=False)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',args.defense_port or 0));port=sock.getsockname()[1]
    env=os.environ.copy();env.update(DATABASE_URL=make_conninfo(**{**source,'dbname':name}),
        INITIAL_ADMIN_USERNAME='release_admin',INITIAL_ADMIN_PASSWORD=secrets.token_urlsafe(24),
        ISO_ASSESSOR_PASSWORD=secrets.token_urlsafe(24),ISO_SOURCE_DBNAME=source['dbname'],
        ISO_ISOLATED_DIRECTORY=str(directory),ISO_ISOLATED_PORT=str(port),ISO_ISOLATED_TEST='1',
        ISO_ISOLATED_DBNAME=name,UI_BASE_URL=f'http://127.0.0.1:{port}',ISO_PYTHON_EXE=sys.executable)
    report=dict(protocol='isolated-real-write-acceptance-v1',checked_at=datetime.now(ZoneInfo('Asia/Bangkok')).isoformat(),
        database=name,test_data_only=True,human_assessment=False,professional_approval=False,
        api_mocked=False,passed=False,database_dropped=False,main_table_counts_unchanged=False)
    if args.defense_demo:
        files = ('run_isolated_acceptance.py', 'agent_core/react_collection.py',
                 'frontend-react/tests/live-a88-react.spec.js',
                 'frontend-react/tests/support/a88-defense-flow.js')
        report['code_state'] = dict(
            head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
            sha256={name:sha256((ROOT/name).read_bytes()).hexdigest() for name in files},
            scope='Local source hashes; historical input is synthetic and current Linux reads are recorded separately')
    if args.record_matrix:
        report['code_state']={'head':subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,text=True,capture_output=True).stdout.strip() or 'NOT_RECORDED_SOURCE_EXPORT',
            'sha256':{str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [
                ROOT/'agent_core/control_matrix.py',ROOT/'agent_core/graph_builder.py',ROOT/'backend/database.py',
                ROOT/'backend/scope56.py',ROOT/'backend/team_api.py',ROOT/'evidence_collectors/control_packages.py',
                ROOT/'evidence_collectors/source_intake.py',ROOT/'configs/control_record_rules.json',
                ROOT/'frontend-react/tests/live-control-matrix.spec.js',ROOT/'run_isolated_acceptance.py',
                ROOT/'agent_core/training_sources.py',ROOT/'backend/assessment_export.py',
                ROOT/'scripts/training_source_fixtures.py',ROOT/'scripts/check_training_exports.py',
                ROOT/'frontend-react/src/AssessmentRunReport.jsx',ROOT/'frontend-react/tests/live-training-sources.spec.js',
                ROOT/'frontend-react/tests/training-source-repair.js',ROOT/'backend/remediation.py',ROOT/'backend/remediation_api.py']}}
        if os.getenv('ISO_ABC_ACCEPTANCE_TRIAL')=='1':
            report['code_state']['sha256'].update({str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [
                ROOT/'scripts/abc_acceptance_fixtures.py', ROOT/'scripts/check_abc_exports.py',
                ROOT/'agent_core/react_collection.py', ROOT/'frontend-react/tests/live-abc-acceptance.spec.js',
                ROOT/'frontend-react/tests/support/abc-business-flow.js',
                ROOT/'frontend-react/tests/support/abc-remediation-flow.js']})
        if os.getenv('ISO_REAL_CONTROL_BATCH')=='1':
            report['code_state']['sha256'].update({str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [
                ROOT/'scripts/run_control_batch.py',ROOT/'scripts/control_batch_snapshot.py',ROOT/'frontend-react/tests/live-control-batch.spec.js']})
        if os.getenv('ISO_OPERATIONAL_SOURCE_TRIAL')=='1':
            report['code_state']['sha256'].update({str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [
                ROOT/'agent_core/operational_sources.py',ROOT/'scripts/a813_source_lab.py',ROOT/'scripts/physical_entry_fixtures.py',
                ROOT/'backend/remediation.py',ROOT/'backend/remediation_api.py',ROOT/'frontend-react/tests/live-operational-sources.spec.js']})
        if os.getenv('ISO_PEOPLE_SOURCE_TRIAL')=='1':
            report['code_state']['sha256'].update({str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [
                ROOT/'agent_core/people_sources.py',ROOT/'scripts/people_source_fixtures.py',ROOT/'frontend-react/tests/live-people-sources.spec.js']})
        if os.getenv('ISO_PHYSICAL_SOURCE_TRIAL')=='1':
            report['code_state']['sha256'].update({str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [
                ROOT/'agent_core/physical_sources.py',ROOT/'scripts/physical_source_fixtures.py',ROOT/'frontend-react/tests/live-people-sources.spec.js']})
        if os.getenv('ISO_TECHNICAL_SOURCE_TRIAL')=='1':
            report['code_state']['sha256'].update({str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [
                ROOT/'agent_core/technical_sources.py',ROOT/'scripts/technical_source_fixtures.py',ROOT/'evidence_collectors/synthetic_test_records.py',ROOT/'frontend-react/tests/live-people-sources.spec.js']})
        if os.getenv('ISO_TRAINING_AWARENESS_TRIAL')=='1':
            report['code_state']['sha256'].update({str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [
                ROOT/'agent_core/training_awareness.py',ROOT/'scripts/training_awareness_fixtures.py',ROOT/'frontend-react/tests/live-training-awareness.spec.js']})
        if os.getenv('ISO_NEW_COMPANY_TRIAL')=='1':
            report['code_state']['sha256'].update({str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [ROOT/'scripts/new_company_source_fixtures.py',ROOT/'frontend-react/tests/live-new-company-sources.spec.js']})
        if os.getenv('ISO_NEW_DOMAIN_TRIAL')=='1':
            report['code_state']['sha256']['scripts/new_domain_source_fixtures.py']=sha256((ROOT/'scripts/new_domain_source_fixtures.py').read_bytes()).hexdigest()
        if os.getenv('ISO_OCR_SOURCE_TRIAL')=='1':
            report['code_state']['sha256'].update({str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [
                ROOT/'evidence_collectors/visual_reader.py',ROOT/'evidence_collectors/source_quality.py',
                ROOT/'backend/enterprise_api.py',ROOT/'frontend-react/src/SourceIntake.jsx',
                ROOT/'scripts/ocr_source_fixtures.py',ROOT/'frontend-react/tests/live-ocr-source.spec.js',ROOT/'docker/ocr.Dockerfile']})
        if os.getenv('ISO_MAPPING_SOURCE_TRIAL')=='1':
            report['code_state']['sha256'].update({str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in [
                ROOT/'evidence_collectors/table_mapping.py',ROOT/'evidence_collectors/mapping_proposals.py',
                ROOT/'evidence_collectors/located_reader.py',ROOT/'backend/enterprise_api.py',ROOT/'frontend-react/src/SourceIntake.jsx',
                ROOT/'frontend-react/src/MappingReview.jsx',ROOT/'scripts/atypical_source_fixtures.py',ROOT/'frontend-react/tests/live-table-mapping.spec.js']})
    if args.remediation_only or args.a88_react_remediation or args.a88_action_benchmark:
        env['ISO_MFA_DEMO_ENABLED']='1'
    if args.a88_action_benchmark:
        env.update(REMEDIATION_SMTP_ENABLED='0', ISO_TEST_A88_NOOP='0', ISO_CLEAN_DEMO='0',
                   COMPLIANCE_OLLAMA_HOST='127.0.0.1')
    if args.training:
        env.update(REMEDIATION_SMTP_ENABLED='0', ISO_ARTIFACT_DIRECTORY=str(directory))
        env['ISO_TRAINING_SEMANTIC_MODEL']=os.environ.get('ISO_CLEAN_DEMO_MODEL','')
        if args.training_topics:
            filename='training-scenario-cases.json' if args.training_topics=='basic' else 'training-scenario-adversarial.json'
            env.update(ISO_TRAINING_SCENARIO_BANK='1',ISO_TRAINING_FOLLOWUP='1',
                       ISO_TRAINING_CASES=str(ROOT/'frontend-react/tests'/filename))
    if args.a813_soa_revalidation:
        env.update(REMEDIATION_SMTP_ENABLED='0')
    if args.a815_soa_report:
        env.update(REMEDIATION_SMTP_ENABLED='0', ISO_A815_SOA_REPORT=str(args.a815_soa_report.resolve()))
    if args.a819_soa_bundle:
        env.update(REMEDIATION_SMTP_ENABLED='0', ISO_A819_SOA_BUNDLE=str(args.a819_soa_bundle.resolve()))
    if args.verify_a819_catalog:
        env.update(OLLAMA_HOST='http://127.0.0.1:11434', OLLAMA_MODEL='qwen2.5:7b',
                   ISO_A819_REACT_LIVE_READS='0', ISO_CLEAN_DEMO='0')
    if args.clean_demo:
        env['ISO_CLEAN_DEMO']='1'
        if args.record_matrix:env['ISO_RECORD_MATRIX']='1'
        report['model_mode']='LOCAL_OLLAMA' if env.get('ISO_CLEAN_DEMO_MODEL') else 'MOCK_TEST_ONLY'
        if env.get('ISO_QA_PROVIDER_FAILURE'):
            if env['ISO_QA_PROVIDER_FAILURE']!='connection':
                parser.error('Unknown disposable provider fault')
            report['model_mode']='FAULT_INJECTION_LOCAL_PROVIDER_UNAVAILABLE'
    if args.artifact_dir:
        env['ISO_ARTIFACT_DIRECTORY'] = str(directory)
    if args.a88_react_remediation:
        env['ISO_TEST_A88_REACT_LINK']='1'
    if args.defense_demo:
        env['ISO_DEFENSE_ACCEPTANCE']='1'
    if args.a88_react_only or args.a819_react_only:
        env['ISO_A88_REACT_LIVE_READS']='1' if args.a88_react_only else '0'
        env['ISO_A819_REACT_LIVE_READS']='1' if args.a819_react_only else '0'
        env['OLLAMA_MODEL']='qwen2.5:7b'
        env['OLLAMA_HOST']='http://127.0.0.1:11434'
    if args.extended:
        env['ISO_ISOLATED_CANDIDATE_PATH']=str(prepare_regression_candidate(directory))
        env['ISO_ISOLATED_ORCHESTRATION_RECEIPT']=str(directory/'orchestration-receipt.json')
        env['ISO_ISOLATED_CANDIDATE_ENGINE']=args.candidate_engine
        report['extended_orchestration']=dict(batch_engine='real-configured-Ollama',candidate_engine=args.candidate_engine,
            candidate_data='modified-known-fixture-transport-regression-not-independent')
    child=None;created=False
    def counts(connection):
        with connection.cursor() as cur:
            result={}
            for table in ('evidence','evaluations','team_users'):
                cur.execute('SELECT to_regclass(%s)', (table,))
                if cur.fetchone()[0] is None:
                    result[table]=None
                    continue
                cur.execute(sql.SQL('SELECT COUNT(*) FROM {}').format(sql.Identifier(table)))
                result[table]=cur.fetchone()[0]
            return result
    with psycopg.connect(os.environ['DATABASE_URL'],autocommit=True) as admin:
        before=counts(admin)
        try:
            admin.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(name)));created=True
            with (directory/'backend.log').open('w',encoding='utf-8') as log:
                def launch():
                    nonlocal child
                    child=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'--serve'],cwd=ROOT,env=env,
                        stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
                    for _ in range(90):
                        if child.poll() is not None:raise RuntimeError('Isolated backend exited; see work/ log')
                        try:
                            if requests.get(env['UI_BASE_URL']+'/openapi.json',timeout=1).status_code==200:return
                        except requests.RequestException:pass
                        time.sleep(.5)
                    raise RuntimeError('Isolated backend startup timed out')
                def restart():
                    stop_backend(child);launch()
                if not args.a88_action_benchmark:
                    launch()
                runner=ROOT/'frontend-react/node_modules/@playwright/test/cli.js'
                specs=['tests/live-isolated.spec.js']+(['tests/live-orchestration.spec.js'] if args.extended else [])+(['tests/live-remediation.spec.js'] if args.remediation else [])+(['tests/live-z-governance.spec.js'] if args.governance else [])+(['tests/live-zz-clients.spec.js'] if args.clients else [])+(['tests/live-zzz-employee-workflows.spec.js'] if args.employee_workflows else [])
                if args.handover_only:specs=['tests/live-zzz-employee-workflows.spec.js']
                if args.training:specs=['tests/live-training.spec.js']
                if args.clean_demo:specs=['tests/live-clean-demo.spec.js']
                if args.clean_demo and env.get('ISO_REMEDIATION_REVISIONS')=='1':specs=['tests/live-remediation-revisions.spec.js']
                if args.record_matrix:specs=['tests/live-control-matrix.spec.js']
                if args.record_matrix and env.get('ISO_ABC_ACCEPTANCE_TRIAL')=='1':
                    specs=['tests/live-abc-acceptance.spec.js']
                if args.record_matrix and env.get('ISO_GITHUB_READ_TRIAL')=='1':specs=['tests/live-github-reads.spec.js']
                if args.record_matrix and env.get('ISO_TRAINING_SOURCE_TRIAL')=='1':specs=['tests/live-training-sources.spec.js']
                if args.record_matrix and env.get('ISO_REAL_CONTROL_BATCH')=='1':specs=['tests/live-control-batch.spec.js']
                if args.record_matrix and env.get('ISO_OPERATIONAL_SOURCE_TRIAL')=='1':specs=['tests/live-operational-sources.spec.js']
                if args.record_matrix and env.get('ISO_PEOPLE_SOURCE_TRIAL')=='1':specs=['tests/live-people-sources.spec.js']
                if args.record_matrix and env.get('ISO_PHYSICAL_SOURCE_TRIAL')=='1':specs=['tests/live-people-sources.spec.js']
                if args.record_matrix and env.get('ISO_TECHNICAL_SOURCE_TRIAL')=='1':specs=['tests/live-people-sources.spec.js']
                if args.record_matrix and env.get('ISO_TRAINING_AWARENESS_TRIAL')=='1':specs=['tests/live-training-awareness.spec.js']
                if args.record_matrix and env.get('ISO_AWARENESS_V3_TRIAL')=='1':specs=['tests/live-multitool-awareness.spec.js']
                if args.record_matrix and env.get('ISO_NEW_COMPANY_TRIAL')=='1':specs=['tests/live-new-company-sources.spec.js']
                if args.record_matrix and env.get('ISO_OCR_SOURCE_TRIAL')=='1':specs=['tests/live-ocr-source.spec.js']
                if args.record_matrix and env.get('ISO_MAPPING_SOURCE_TRIAL')=='1':specs=['tests/live-table-mapping.spec.js']
                if args.clean_demo and env.get('ISO_WEBSITE_SURFACE_TRIAL')=='1':specs=['tests/live-website-surface.spec.js']
                if args.clean_demo and env.get('ISO_QA_PERMISSION_SWEEP')=='1':specs=['tests/live-pre-defense-permissions.spec.js']
                if args.clean_demo and env.get('ISO_QA_PROVIDER_FAILURE')=='connection':specs=['tests/live-provider-disconnect.spec.js']
                if args.three_control_soa:specs=['tests/live-three-control-soa.spec.js']
                if args.a813_soa_revalidation:specs=['tests/live-a813-soa-revalidation.spec.js']
                if args.a815_soa_report:specs=['tests/live-a815-soa.spec.js']
                if args.a819_soa_bundle:specs=['tests/live-a819-soa.spec.js']
                if args.verify_a819_catalog:specs=['tests/live-a819-catalog.spec.js']
                if args.remediation_only:specs=['tests/live-remediation-mfa.spec.js']
                if args.blind_handoff_only:specs=['tests/live-blind-handoff.spec.js']
                if args.a88_react_only:
                    seed_a88_react(admin,env['DATABASE_URL'],directory)
                    if args.keep_a88_draft or args.defense_demo:
                        handoff_accounts=prepare_a88_handoff_accounts(env)
                        env['ISO_DEFENSE_OPERATOR_PASSWORD']=handoff_accounts['a88_operator']
                        env['ISO_DEFENSE_VERIFIER_PASSWORD']=handoff_accounts['a88_verifier']
                    restart()
                    specs=['tests/live-a88-react.spec.js']
                if args.a819_react_only:
                    seed_a819_react(env['DATABASE_URL'],directory)
                    restart()
                    specs=['tests/live-a88-react.spec.js']
                if args.a88_action_benchmark:
                    benchmark=output.resolve().parent/'benchmark'
                    module = ('scripts.a88_lab_case' if env.get('ISO_ISOLATED_A88_CASE')
                              else 'scripts.a88_action_benchmark')
                    result=subprocess.run([sys.executable,'-X','utf8','-m',module,
                                           '--output',str(benchmark)],cwd=ROOT,env=env,capture_output=True,
                                          text=True,encoding='utf-8',errors='replace',timeout=420)
                    (directory/'action-benchmark.log').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
                    report.update(benchmark_exit_code=result.returncode, benchmark_result=str(benchmark/'report.json'))
                else:
                    browser_timeout=5400 if env.get('ISO_ABC_ACCEPTANCE_TRIAL')=='1' else 1800 if args.record_matrix or args.training and env.get('ISO_TRAINING_SCENARIO_BANK')=='1' else 900 if args.candidate_engine=='llm' or args.remediation else 420 if args.extended else 240
                    env['ISO_TEST_PYTHON'] = sys.executable
                    with (directory/'browser.log').open('w',encoding='utf-8') as browser_log:
                        result=subprocess.run(['node',str(runner),'test',*specs,'--workers=1','--reporter=list','--output',str(directory/'browser-results')]+(['--config=acceptance-screens.config.mjs'] if env.get('ISO_TEST_SCREENSHOTS')=='1' else [])+(['--headed'] if args.headed else []),
                            cwd=ROOT/'frontend-react',env=env,stdout=browser_log,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',timeout=browser_timeout)
                    report['browser_exit_code']=result.returncode
                report['passed']=result.returncode==0
                if args.verify_job_retry and report['passed']:
                    report['job_retry'] = verify_job_retry(env, restart, directory)
                if args.handover_only and report['passed'] and args.artifact_dir:
                    report['handover'] = verify_handover_database(env, directory)
                if args.training and report['passed']:
                    proof=json.loads((directory/'training-proof.json').read_text(encoding='utf-8'))
                    downloaded=json.loads((directory/'training-report.json').read_text(encoding='utf-8'))
                    record=downloaded['assessment_scoped_request']
                    with psycopg.connect(env['DATABASE_URL']) as con:
                        saved=con.execute('SELECT version,document FROM employee_workflow_requests WHERE assessment_id=%s AND request_id=%s',
                                          (proof['assessment_id'],record['request_id'])).fetchone()
                    if saved!=(record['version'],record['document']):
                        if saved is None:
                            raise ValueError('Training report request is absent from PostgreSQL')
                        fields=sorted(k for k in saved[1].keys()|record['document'].keys()
                                      if saved[1].get(k)!=record['document'].get(k))
                        raise ValueError(f'Training report and PostgreSQL disagree: {fields}')
                    report['training']={**proof,'postgres_matches_report':True}
                    if args.keep_training:
                        seal_a88_handoff_access(directory/'training-access.dpapi',{'release_admin':env['INITIAL_ADMIN_PASSWORD']})
                        report['retained_training']={'port':port,'url':env['UI_BASE_URL']+proof['route']}
                if args.record_matrix and env.get('ISO_GITHUB_READ_TRIAL')=='1' and report['passed']:
                    proof=json.loads((directory/'github-proof.json').read_text(encoding='utf8'))
                    if {r['control_id'] for r in proof}!={'A.8.25','A.8.28','A.8.32'}:
                        raise ValueError('Missing GitHub trial control')
                    with psycopg.connect(env['DATABASE_URL']) as con:
                        for row in proof:
                            saved=con.execute('SELECT status,control_id FROM agent_jobs WHERE job_id=%s',(row['job_id'],)).fetchone()
                            if saved!=('SUCCEEDED',row['control_id']):raise ValueError('GitHub report job differs from PostgreSQL')
                    events=[json.loads(line) for line in (directory/'record-matrix-ollama.jsonl').read_text(encoding='utf8').splitlines()]
                    if not {r['control_id'] for r in proof}<={e['control_id'] for e in events if e['status_code']==200}:
                        raise ValueError('Missing real Ollama response for GitHub trial')
                    report['github_trial']={'reports':proof,'postgres_matches':True,'ollama_http_200':sum(e['status_code']==200 for e in events)}
                if args.record_matrix and env.get('ISO_GITHUB_READ_TRIAL')!='1' and report['passed']:
                    proof=json.loads((directory/'record-matrix-56.json').read_text(encoding='utf-8'))
                    with psycopg.connect(env['DATABASE_URL']) as con:
                        from scripts.run_control_batch import validate_persisted_citations
                        validate_persisted_citations(con,proof)
                    report['record_matrix']={'controls':proof['exercised_controls'],'postgres_citations_match':True,
                        'classification':('OCR reading gate plus generic model/rubric assessment; inspect actual trace' if
                            env.get('ISO_OCR_SOURCE_TRIAL')=='1' else 'deterministic supplied-record rules; not model grading')}
                    if env.get('ISO_CLEAN_DEMO_MODEL'):
                        events=[json.loads(line) for line in (directory/'record-matrix-ollama.jsonl').read_text(encoding='utf-8').splitlines()]
                        if not {r['control_id'] for r in proof['results']}<={e['control_id'] for e in events if e['status_code']==200}:
                            raise ValueError('Missing real Ollama HTTP response for a selected control')
                        report['record_matrix']['ollama_http_200']=sum(e['status_code']==200 for e in events)
                    if args.keep_record_matrix:
                        seal_a88_handoff_access(directory/'record-matrix-access.dpapi',{'release_admin':env['INITIAL_ADMIN_PASSWORD']})
                        first=proof['results'][0]
                        report['retained_record_matrix']={'port':port,'url':env['UI_BASE_URL']+
                            f"/#view=scope56&assessment={proof['assessment_id']}&control={first['control_id']}&job={first['job_id']}"}
                if args.a813_soa_revalidation and report['passed']:
                    proof=json.loads((directory/'a813-review-revalidation-proof.json').read_text(encoding='utf-8'))
                    if not proof['soa_row_opens_records']:
                        raise ValueError('A.8.13 SoA evidence trace is incomplete')
                    report['a813']={key:proof[key] for key in ('assessment_id','sources','archive','soa_row_opens_records')}
                    if args.keep_a813_soa:
                        seal_a88_handoff_access(directory/'a813-access.dpapi',{'release_admin':env['INITIAL_ADMIN_PASSWORD']})
                        route=f"/#view=scope56&control=A.8.13&assessment={proof['assessment_id']}"
                        report['retained_a813_soa']={'port':port,'url':env['UI_BASE_URL']+route}
                if args.a815_soa_report and report['passed']:
                    proof=json.loads((directory/'a815-soa-proof.json').read_text(encoding='utf-8'))
                    if not proof['soa_row_opens_records']:
                        raise ValueError('A.8.15 SoA evidence trace is incomplete')
                    report['a815']={key:proof[key] for key in ('assessment_id','sources','received','missing','export_sha256')}
                    if args.keep_a815_soa:
                        seal_a88_handoff_access(directory/'a815-access.dpapi',{'release_admin':env['INITIAL_ADMIN_PASSWORD']})
                        report['retained_a815_soa']={'port':port,'url':env['UI_BASE_URL']+proof['route']}
                if args.verify_a819_catalog and report['passed']:
                    proof=json.loads((directory/'a819-catalog-ui.json').read_text(encoding='utf-8'))
                    report['a819_catalog_ui']=proof
                    if args.keep_a819_soa:
                        seal_a88_handoff_access(directory/'a819-access.dpapi',{'release_admin':env['INITIAL_ADMIN_PASSWORD']})
                        report['retained_a819_soa']={'port':port,'url':env['UI_BASE_URL']+proof['reports'][0]['route']}
                elif args.a819_soa_bundle and report['passed']:
                    proof=json.loads((directory/'a819-soa-proof.json').read_text(encoding='utf-8'))
                    if not proof['soa_row_opens_records']:
                        raise ValueError('A.8.19 SoA evidence trace is incomplete')
                    report['a819']={key:proof[key] for key in ('assessment_id','sources','package','cases','export_sha256')}
                    if args.keep_a819_soa:
                        seal_a88_handoff_access(directory/'a819-access.dpapi',{'release_admin':env['INITIAL_ADMIN_PASSWORD']})
                        report['retained_a819_soa']={'port':port,'url':env['UI_BASE_URL']+proof['route']}
                if args.remediation and result.returncode==0:
                    def remediation_snapshot():
                        s=requests.Session();login=s.post(env['UI_BASE_URL']+'/api/auth/login',json={'username':'release_admin','password':env['INITIAL_ADMIN_PASSWORD']},timeout=15)
                        login.raise_for_status();s.headers['Authorization']='Bearer '+login.json()['access_token']
                        try:
                            aid=s.get(env['UI_BASE_URL']+'/api/assessments',timeout=15).json()[0]['assessment_id']
                            response=s.get(env['UI_BASE_URL']+f'/api/assessments/{aid}/remediation',timeout=30);response.raise_for_status()
                            records=response.json()['records']
                            if not args.governance:return records
                            governance=s.get(env['UI_BASE_URL']+f'/api/assessments/{aid}/governance',timeout=30);governance.raise_for_status()
                            snapshot={'remediation':records,'governance':governance.json()['records']}
                            if args.clients:
                                client_response=s.get(env['UI_BASE_URL']+'/api/clients',timeout=15);client_response.raise_for_status()
                                snapshot['clients']=client_response.json()
                                snapshot['client_inventory']={}
                                snapshot['client_remediation']={}
                                snapshot['client_timelines']={}
                                snapshot['client_assessment_requests']={}
                                if args.employee_workflows:snapshot['employee_workflows']={}
                                for client in snapshot['clients']['clients']:
                                    timeline=s.get(env['UI_BASE_URL']+f"/api/clients/{client['client_id']}/timeline",timeout=30);timeline.raise_for_status()
                                    snapshot['client_timelines'][client['client_id']]=timeline.json()
                                    for campaign in client['campaigns']:
                                        company=s.get(env['UI_BASE_URL']+f"/api/assessments/{campaign['assessment_id']}/enterprise/company",timeout=15);company.raise_for_status()
                                        snapshot['client_inventory'][campaign['assessment_id']]=company.json()
                                        records=s.get(env['UI_BASE_URL']+f"/api/assessments/{campaign['assessment_id']}/remediation",timeout=15);records.raise_for_status()
                                        snapshot['client_remediation'][campaign['assessment_id']]=records.json()['records']
                                        assessment_requests=s.get(env['UI_BASE_URL']+f"/api/assessments/{campaign['assessment_id']}/enterprise/assessment-requests",timeout=15);assessment_requests.raise_for_status()
                                        snapshot['client_assessment_requests'][campaign['assessment_id']]=assessment_requests.json()['requests']
                                        if args.employee_workflows:
                                            workflow=s.get(env['UI_BASE_URL']+f"/api/assessments/{campaign['assessment_id']}/employee-workflows",timeout=15);workflow.raise_for_status()
                                            snapshot['employee_workflows'][campaign['assessment_id']]=workflow.json()
                                with requests.Session() as owner_session:
                                    login=owner_session.post(env['UI_BASE_URL']+'/api/auth/login',json={'username':'employee_participant' if args.handover_only else 'client_a_owner','password':env['ISO_ASSESSOR_PASSWORD']},timeout=15);login.raise_for_status()
                                    owner_session.headers['Authorization']='Bearer '+login.json()['access_token']
                                    mine=owner_session.get(env['UI_BASE_URL']+'/api/assessments',timeout=15);mine.raise_for_status()
                                    snapshot['client_owner_campaigns']=mine.json()
                                    assert len(snapshot['client_owner_campaigns'])==1,'Client-only user gained legacy or foreign membership after restart'
                                    owner_session.post(env['UI_BASE_URL']+'/api/auth/logout',timeout=15)
                            return snapshot
                        finally:s.post(env['UI_BASE_URL']+'/api/auth/logout',timeout=15)
                    before_restart=remediation_snapshot();restart()
                    after_restart=remediation_snapshot()
                    report['remediation_restart_persistence']=before_restart==after_restart
                    if not report['remediation_restart_persistence']:
                        report['restart_changed_sections']=[k for k in before_restart if before_restart[k]!=after_restart.get(k)]
                    report['remediation_receipt']={'origin':'SYNTHETIC_DISPOSABLE_DATABASE_ONLY',
                        'records':before_restart,'human_assessment':False,'professional_approval':False}
                    report['passed']=report['passed'] and report['remediation_restart_persistence']
                if args.extended and (directory/'orchestration-receipt.json').is_file():
                    report['orchestration_receipt']=json.loads((directory/'orchestration-receipt.json').read_text(encoding='utf-8'))
                if args.verify_restart and result.returncode==0:report['restart_recovery']=verify_restart(env,restart)
                with psycopg.connect(env['DATABASE_URL']) as con:report['synthetic_database_counts']=counts(con)
                if args.keep_a88_draft and report['passed']:
                    from evidence_collectors.a88_live_reads import ASSESSMENT
                    link=json.loads((directory/'a88-react-remediation-link.json').read_text(encoding='utf-8'))
                    if link['status']!=('REWORK' if args.defense_demo else 'PENDING_APPROVAL'):
                        raise ValueError('Expected a draft awaiting professional approval')
                    seal_a88_handoff_access(directory/'a88-access.dpapi',handoff_accounts)
                    report['retained_a88_draft']={key:link[key] for key in ('job_id','finding_id','action_id','baseline_id','status')}
                    report['retained_a88_draft'].update(assessment_id=ASSESSMENT,port=port)
        except Exception as exc:
            report['passed']=False
            report['error']=type(exc).__name__+': '+str(exc)
        finally:
            report['main_table_counts_unchanged']=counts(admin)==before
            keep=report['passed'] and report['main_table_counts_unchanged'] and any(
                report.get(key) for key in ('retained_a88_draft','retained_training','retained_a813_soa',
                                            'retained_a815_soa','retained_a819_soa','retained_record_matrix'))
            if not keep:
                report.pop('retained_a88_draft',None)
                report.pop('retained_training',None)
                report.pop('retained_a813_soa',None)
                report.pop('retained_a815_soa',None)
                report.pop('retained_a819_soa',None)
                report.pop('retained_record_matrix',None)
                stop_backend(child)
            if created and not keep:
                validate_database(name,source['dbname'])
                admin.execute(sql.SQL('DROP DATABASE {} WITH (FORCE)').format(sql.Identifier(name)))
                report['database_dropped']=True
    report['passed']=report['passed'] and (report['database_dropped'] or keep) and report['main_table_counts_unchanged']
    if args.artifact_dir:
        args.artifact_dir.mkdir(parents=True, exist_ok=False)
        if os.environ.get('ISO_GITHUB_READ_TRIAL')=='1':
            for file in directory.glob('github-*'):
                if file.is_file() and file.suffix in {'.json','.pdf','.xlsx','.png'}:
                    shutil.copy2(file,args.artifact_dir/file.name)
        if os.environ.get('ISO_DEVELOPMENT_EXPORT_TRIAL')=='1':
            for pattern in ('A.8.*-report.json','A.8.*-report.pdf','A.8.*-report.xlsx','development-*.png','technical-source-proof.json'):
                for file in directory.glob(pattern):
                    if file.is_file():shutil.copy2(file,args.artifact_dir/file.name)
        for filename in ('backend.log', 'browser.log', 'retry-browser.log', 'handover.json', 'clean-demo.json',
                         'record-matrix-56.json','training-source-proof.json','record-matrix-soa.json','record-matrix-ollama.jsonl','A.6.2-matrix-report.json','A.7.2-matrix-report.json','A.8.28-matrix-report.json',
                         'collection-steps.png','collection-steps.txt','a88-defense-proof.json','a88-ollama.jsonl',
                         'a88-defense-final.png','a88-defense-final.json','a88-defense-final.pdf','a88-defense-final.xlsx',
                         'action-benchmark.log','training-proof.json','training-report.json','training-source.txt','ac06-answers-result.json',
                         'session-report.json','session-after-reload.png','soa-three-controls.json',
                         'domain-locked-expected.json','people-source-proof.json',
                         'a813-review-revalidation-proof.json','a813-soa-final.json','a813-current-review.png',
                         'a815-soa-proof.json','a815-soa-final.json','application-positive.log','receiver-receipt.json',
                         'application-control.log','receiver-search-control.json',
                         'a819-soa-proof.json','a819-soa-final.json','a819-soa-row.png',
                         'a819-catalog-ui.json','a819-S03-ui.json','a819-S02-ui.json','a819-S03-ui.png','a819-S02-ui.png'):
            file = directory / filename
            if file.is_file():
                shutil.copyfile(file, args.artifact_dir / filename)
        for filename in ('handover-before-after.pdf', 'handover-before-after.xlsx', 'receipt-original.txt'):
            file = next(directory.glob(f'browser-results/*/{filename}'), None)
            if file:
                shutil.copyfile(file, args.artifact_dir / filename)
        if env.get('ISO_HR_BUSINESS_TRIAL')=='1':
            for cid in ('A.6.1','A.6.5'):
                for file in directory.glob(cid+'-*-report.*'):
                    shutil.copyfile(file,args.artifact_dir/file.name)
    report['note']='Synthetic integration test only. Real requests on a disposable database; no member grades, source validation or professional SoA approval.'
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x',encoding='utf-8') as stream:json.dump(report,stream,ensure_ascii=False,indent=2)
    print(json.dumps(report,ensure_ascii=True))
    return 0 if report['passed'] else 1


if __name__=='__main__':
    if sys.argv[1:]==['--serve']:serve()
    else:raise SystemExit(main())
