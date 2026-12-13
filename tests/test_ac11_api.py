from contextlib import contextmanager
from copy import deepcopy
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import pytest

from backend import ac11_api as api
from backend.team_api import require_user
from compliance_ai import ac11 as core


@pytest.fixture
def trial(monkeypatch):
    aid, proposer, operator, approver, verifier = (uuid4() for _ in range(5))
    actor = {'user_id':str(proposer),'role':'consultant'}
    documents={}
    class Row:
        def __init__(self,row):self.row=row
        def fetchone(self):return self.row
    class Connection:
        def execute(self,sql,args=()):
            if sql.startswith('INSERT INTO ac11_trials'):
                documents[str(args[1])]=deepcopy(args[3].obj)
            if 'SELECT document' in sql and 'request_key' in sql:return Row(None)
            if 'SELECT 1 FROM remediation_roles' in sql:return Row((1,))
            return Row(None)
        def commit(self):pass
    @contextmanager
    def connection():yield Connection()
    def scope(a,u):
        if a!=aid:raise HTTPException(403,'Sai đợt')
    def load(con,a,i):
        if a!=aid or str(i) not in documents:raise HTTPException(404)
        return deepcopy(documents[str(i)])
    def save(con,a,doc):documents[doc['id']]=deepcopy(doc)
    monkeypatch.setattr(api,'require_campaign',scope)
    monkeypatch.setattr(api,'membership',lambda a,u:u['role'])
    monkeypatch.setattr(api,'get_connection',connection)
    monkeypatch.setattr(api,'load',load)
    monkeypatch.setattr(api,'save',save)
    monkeypatch.setenv('ISO_AC11_TRANSPORT','MOCK_TEST_ONLY')
    monkeypatch.setenv('ISO_AC11_MOCK_ASSESSMENTS',str(aid))
    app=FastAPI();app.include_router(api.router)
    app.dependency_overrides[require_user]=lambda:actor.copy()
    return TestClient(app),aid,actor,documents,proposer,operator,approver,verifier


def test_default_blocked_and_wrong_campaign(trial,monkeypatch):
    client,aid,_,_,_,operator,_,_=trial
    monkeypatch.delenv('ISO_AC11_TRANSPORT')
    assert client.get(f'/api/assessments/{aid}/ac11').json()['state']=='BLOCKED'
    assert client.post(f'/api/assessments/{aid}/ac11/plans',json={
        'operator':str(operator),'request_key':'trial-key-123'}).status_code==409
    assert client.get(f'/api/assessments/{uuid4()}/ac11').status_code==403


@pytest.mark.parametrize('driver',['MOCK_TEST_ONLY','WINDOWS_PORT_TEST'])
def test_api_complete_workflow_and_tenant_guards(trial,monkeypatch,driver):
    if driver=='WINDOWS_PORT_TEST': enable_windows(trial,monkeypatch)
    client,aid,actor,documents,proposer,operator,approver,verifier=trial
    base=f'/api/assessments/{aid}/ac11'
    response=client.post(base+'/plans',json={'operator':str(operator),'request_key':'trial-key-123'})
    assert response.status_code==201,response.text
    doc=response.json();identifier=doc['id']
    def command(name,who,role):
        actor.update(user_id=str(who),role=role)
        latest=documents[identifier]
        return client.post(base+f'/plans/{identifier}/{name}',json={
            'expected_version':latest['version'],'plan_hash':latest['plan_hash'],
            'note':'Dữ liệu thử, đọc đúng nguồn và đúng phạm vi'})
    assert command('execute',operator,'operator').status_code==409
    assert command('approve',proposer,'consultant').status_code==409
    assert command('approve',approver,'consultant').status_code==200
    assert command('execute',verifier,'verifier').status_code==403
    assert command('execute',operator,'operator').json()['state']=='WAITING_VERIFICATION'
    assert command('execute',operator,'operator').json()['state']=='WAITING_VERIFICATION'
    assert command('verify',verifier,'verifier').status_code==409
    assert command('measure',operator,'operator').json()['state']=='AWAITING_VERIFICATION'
    assert command('verify',verifier,'verifier').json()['state']=='VERIFIED'
    assert command('recover',approver,'consultant').json()['state']=='ROLLED_BACK'
    raw=client.get(base+f'/plans/{identifier}/report.json').json()
    assert raw['transport']=='MOCK_TEST_ONLY' and not raw['actual_lab_execution']
    assert all(core.digest(e['payload'])==e['sha256'] for e in raw['evidence'])
    assert client.get(base.replace(str(aid),str(uuid4()))+f'/plans/{identifier}/report.json').status_code==403
    assert client.get(base+f'/plans/{uuid4()}/report.json').status_code==404
    assert len([e for e in raw['history'] if e['event']=='EXECUTE'])==1
    if driver=='WINDOWS_PORT_TEST':
        assert raw['transport_id']==driver
        assert {'what_if','set_timeout','restore_checkpoint'} <= {e['operation'] for e in raw['transport_trace']}


def test_interrupted_intent_never_redispatches(trial):
    client,aid,actor,documents,proposer,operator,approver,_=trial
    before=api.fixture(aid)
    doc=core.propose(before.binding,proposer,operator,300,'policy-v1',api.script_hash(),core.MockTransport(before))
    core.approve(doc,approver,'consultant','Duyệt giả lập theo đúng kế hoạch')
    doc.update(execute_claimed=True,mock_current=before.model_dump(mode='json'))
    documents[doc['id']]=doc
    actor.update(user_id=str(operator),role='operator')
    response=client.post(f'/api/assessments/{aid}/ac11/plans/{doc["id"]}/execute',json={
        'expected_version':doc['version'],'plan_hash':doc['plan_hash']})
    assert response.json()['state']=='UNKNOWN_OUTCOME'
    assert not any(e['event']=='EXECUTE' for e in response.json()['history'])


@pytest.mark.parametrize('field,value',[('command','powershell'),('target_seconds',600),('vm_id',str(uuid4())),('transport_id','WINRM')])
def test_request_cannot_inject_tool_target_or_policy(trial,field,value):
    client,aid,_,_,_,operator,_,_=trial
    body={'operator':str(operator),'request_key':'trial-key-123',field:value}
    assert client.post(f'/api/assessments/{aid}/ac11/plans',json=body).status_code==422


def enable_windows(trial,monkeypatch):
    from compliance_ai.ac11_transports import Registry
    from scripts.ac11_trial import trial_factory
    client=trial[0]
    registry=Registry();registry.register_windows_test_port(trial_factory,isolated=True)
    client.app.dependency_overrides[api.get_registry]=lambda:registry
    monkeypatch.setenv('ISO_AC11_TRANSPORT','WINDOWS_PORT_TEST')
    monkeypatch.setenv('ISO_AC11_DISPOSABLE','1');monkeypatch.setenv('ISO_ISOLATED_TEST','1')
    return registry


def approved_windows(trial,monkeypatch):
    enable_windows(trial,monkeypatch)
    client,aid,actor,documents,_,operator,approver,_=trial
    base=f'/api/assessments/{aid}/ac11'
    r=client.post(base+'/plans',json={'operator':str(operator),'request_key':'windows-key-123'})
    assert r.status_code==201,r.text
    identifier=r.json()['id']
    def command(name,who,role):
        actor.update(user_id=str(who),role=role)
        doc=documents[identifier]
        return client.post(base+f'/plans/{identifier}/{name}',json={'expected_version':doc['version'],
            'plan_hash':doc['plan_hash'],'note':'Dữ liệu thử, đúng phạm vi và nguồn'})
    assert command('approve',approver,'consultant').status_code==200
    return identifier,command


@pytest.mark.parametrize('fault,expected',[
    ('vm_id','BLOCKED'),('checkpoint_id','BLOCKED'),('user_sid','BLOCKED'),
    ('profile_id','BLOCKED'),('checkpoint_missing','BLOCKED'),('script_hash','BLOCKED'),
    ('timeout','UNKNOWN_OUTCOME'),('measurement_failure','REWORK'),
    ('recovery_failure','RECOVERY_FAILED')])
def test_windows_port_errors_through_api(trial,monkeypatch,fault,expected):
    identifier,command=approved_windows(trial,monkeypatch)
    _,_,_,documents,_,operator,approver,_=trial
    documents[identifier]['transport_snapshot']['fault']=fault
    result=command('execute',operator,'operator')
    assert result.status_code==200,result.text
    if fault in ('measurement_failure','recovery_failure'):
        assert command('measure',operator,'operator').status_code==200
    if fault=='recovery_failure':assert command('recover',approver,'consultant').status_code==200
    doc=documents[identifier]
    assert doc['state']==expected and doc['actual_lab_execution'] is False
    calls=doc['transport_snapshot']['calls'].count('apply')
    assert command('execute',operator,'operator').status_code==200
    assert documents[identifier]['transport_snapshot']['calls'].count('apply')==calls
    if fault in ('vm_id','checkpoint_id','user_sid','profile_id','checkpoint_missing','script_hash'):
        assert calls==0


def test_registry_change_expiry_and_config_hash_fail_closed(trial,monkeypatch):
    from datetime import datetime
    identifier,command=approved_windows(trial,monkeypatch)
    _,_,_,documents,_,operator,_,_=trial
    old=deepcopy(documents[identifier])
    monkeypatch.setenv('ISO_AC11_TRANSPORT','MOCK_TEST_ONLY')
    assert command('execute',operator,'operator').status_code==409
    monkeypatch.setenv('ISO_AC11_TRANSPORT','WINDOWS_PORT_TEST')
    class Expired:
        @staticmethod
        def now(tz):return datetime.fromisoformat(old['plan']['expires_at'])
    monkeypatch.setattr(core,'datetime',Expired)
    assert command('execute',operator,'operator').status_code==409
    assert documents[identifier]==old


def test_unregistered_windows_never_falls_back(trial,monkeypatch):
    client,aid,_,_,_,operator,_,_=trial
    monkeypatch.setenv('ISO_AC11_TRANSPORT','WINDOWS_PORT_TEST')
    r=client.get(f'/api/assessments/{aid}/ac11')
    assert r.json()['state']=='BLOCKED'
    assert client.post(f'/api/assessments/{aid}/ac11/plans',json={
        'operator':str(operator),'request_key':'unknown-1234'}).status_code==409


def test_disabled_transport_keeps_historical_export(trial,monkeypatch):
    identifier,command=approved_windows(trial,monkeypatch)
    client,aid,_,documents,_,operator,_,_=trial
    before=deepcopy(documents[identifier])
    monkeypatch.setenv('ISO_AC11_TRANSPORT','BLOCKED')
    assert client.get(f'/api/assessments/{aid}/ac11/plans/{identifier}/report.json').json()==before
    assert command('execute',operator,'operator').status_code==409
    assert documents[identifier]==before
