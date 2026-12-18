import json
from unittest.mock import Mock
import pytest
from evidence_collectors import github_reads as g
from agent_core import react_collection as react


@pytest.fixture
def scope(monkeypatch,tmp_path):
    monkeypatch.setattr(g,'STORAGE_ROOT',tmp_path)
    monkeypatch.setenv('ISO_GITHUB_READS','1');monkeypatch.setenv('ISO_GITHUB_ASSESSMENTS','lab')
    monkeypatch.setenv('ISO_GITHUB_COMMIT','a'*40)


def response(data,status=200,headers=None):
    r=Mock(status_code=status,headers=headers or {},content=json.dumps(data).encode())
    r.json.return_value=data
    return r


def test_commit_sources_keep_hash_scope_and_no_implied_approval(scope,monkeypatch):
    get=Mock(side_effect=[response({'sha':'a'*40,'files':[{'filename':'a.py'}]}),response([]),response([])])
    monkeypatch.setattr(g.requests,'get',get)
    item=g.collect(g.TOOLS[0],'lab','A.8.32',10)
    payload=json.loads(item['content']);assert len(payload['responses'])==3
    assert payload['professional_confirmation'] is False
    assert all(r['sha256'] and r['url'].startswith('https://api.github.com/repos/'+g.REPOSITORY) for r in payload['responses'])
    assert get.call_args.kwargs['allow_redirects'] is False
    assert not any('Authorization' in c.kwargs['headers'] for c in get.call_args_list)


@pytest.mark.parametrize('assessment,control',[('other','A.8.32'),('lab','A.6.1')])
def test_wrong_scope_never_calls_network(scope,monkeypatch,assessment,control):
    get=Mock();monkeypatch.setattr(g.requests,'get',get)
    with pytest.raises(ValueError):g.collect(g.TOOLS[0],assessment,control,10)
    get.assert_not_called()


@pytest.mark.parametrize('status',[403,429,404,302,500])
def test_http_failure_is_not_evidence(scope,monkeypatch,status):
    monkeypatch.setattr(g.requests,'get',lambda *a,**kw:response({},status))
    with pytest.raises(ValueError):g.collect(g.TOOLS[0],'lab','A.8.32',10)


def test_missing_or_cross_repo_actions_fail_closed(scope,monkeypatch):
    monkeypatch.setattr(g.requests,'get',lambda *a,**kw:response({'workflow_runs':[{'head_sha':'b'*40}]}))
    with pytest.raises(ValueError):g.collect(g.TOOLS[1],'lab','A.8.25',10)


def test_graph_offers_tools_only_in_authorized_scope(scope):
    state={'assessment_id':'lab','control_id':'A.8.32','react_observations':[]}
    assert set(g.TOOLS)<=set(react.remaining_tools(state))
    state['assessment_id']='other'
    assert not set(g.TOOLS)&set(react.remaining_tools(state))


def test_network_timeout_is_not_success(scope,monkeypatch):
    monkeypatch.setattr(g.requests,'get',Mock(side_effect=g.requests.Timeout('test')))
    with pytest.raises(g.requests.Timeout):g.collect(g.TOOLS[0],'lab','A.8.32',5)


def test_scope_gate_does_not_treat_ci_as_iso_compliance():
    from agent_core.graph_builder import node_verify
    state=dict(control_id='A.8.25',compliance_status='Compliant',confidence=1.0,rationale='CI success',
        collected_evidences=[dict(evidence_id='g',evidence_type='READONLY_GITHUB',content='{}')],audit_trail=[],
        cited_evidence_ids=['g'])
    # Use the full verifier, including its existing citation/unknown checks.
    result=node_verify(state)
    assert result['compliance_status']=='Insufficient Evidence'


def test_pr_review_is_returned_without_creating_deployment_approval(scope,monkeypatch):
    get=Mock(side_effect=[response({'sha':'a'*40}),response([{'number':3,'base':{'repo':{'full_name':g.REPOSITORY}}}]),
        response([{'state':'APPROVED','commit_id':'a'*40,'submitted_at':'2026-12-18T00:00:00Z'}]),response([])])
    monkeypatch.setattr(g.requests,'get',get)
    payload=json.loads(g.collect(g.TOOLS[0],'lab','A.8.32',10)['content'])
    assert payload['responses'][-2]['data'][0]['state']=='APPROVED'
    assert 'approval' not in payload and get.call_count==4


def test_empty_workflow_is_explicit_not_invented_success(scope,monkeypatch):
    monkeypatch.setattr(g.requests,'get',lambda *a,**kw:response({'workflow_runs':[]}))
    payload=json.loads(g.collect(g.TOOLS[1],'lab','A.8.25',10)['content'])
    assert payload['responses'][0]['data']==[]


def test_failed_live_reads_do_not_prove_noncompliance():
    from agent_core.graph_builder import node_verify
    state=dict(control_id='A.8.32',compliance_status='Non-Compliant',confidence=0.9,rationale='No approval',
        collected_evidences=[],audit_trail=[],cited_evidence_ids=[],react_observations=[{'tool':g.TOOLS[0],'status':'tool_error'}])
    assert node_verify(state)['compliance_status']=='Insufficient Evidence'
