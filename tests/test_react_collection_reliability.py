import time

import ollama

from agent_core import graph_builder, react_collection


def state():
    return dict(control_id='A.8.8',assessment_id='isolated-test',source_mode='user_evidence_only',
                objective='Research rubric',react_enabled=True,collected_evidences=[],audit_trail=[],
                stored_source_counts={'read_configuration':1,'read_inventory':0,'read_probe_receipts':0})


def test_r07_finish_is_reconsidered_without_forcing_a_tool(monkeypatch):
    s=state();calls=[]
    def choose(*args,**kwargs):
        calls.append(kwargs)
        return react_collection.Decision(tool='finish' if len(calls)==1 else 'read_configuration',reason='trial')
    monkeypatch.setattr(react_collection,'select_tool',choose)
    result=react_collection.react_decide(s)
    assert result['react_tool']=='read_configuration' and len(calls)==2
    assert react_collection.remaining_tools(s)==['read_configuration']


def test_r09_unread_metadata_cannot_be_treated_as_contradiction_content():
    s=state();s.update(compliance_status='Non-Compliant',confidence=1,rationale='read adverse source',
                      proposed_evidence_ids=['observed'],collected_evidences=[{'evidence_id':'observed','evidence_type':'EVID_PROBE','content':'observed'}])
    result=graph_builder.node_verify(s)
    assert result['compliance_status']=='Insufficient Evidence'
    assert result['react_finished'] is True
    s['stored_source_counts']['read_configuration']=0
    s['compliance_status']='Non-Compliant'
    assert graph_builder.node_verify(s)['compliance_status']=='Non-Compliant'


def test_provider_retry_bounded_and_errors_retained(monkeypatch):
    s=state();calls=[]
    def choose(*a,**kw):
        calls.append(1);raise ollama.ResponseError('synthetic server error',status_code=503)
    monkeypatch.setattr(react_collection,'select_tool',choose)
    result=react_collection.react_decide(s)
    assert len(calls)==2 and result['react_tool']==''
    assert sum('provider_error' in row for row in result['audit_trail'])==2


def test_expired_budget_and_no_index_do_not_force_collection(monkeypatch):
    s=state();s['react_deadline']=time.monotonic()-1
    monkeypatch.setattr(react_collection,'select_tool',lambda *a,**kw: (_ for _ in ()).throw(AssertionError()))
    assert react_collection.react_decide(s)['react_tool']==''
