import json
from copy import deepcopy
import pytest
from agent_core import graph_builder as graph
from agent_core.control_matrix import TRACE,profiles
from test_control_matrix import fixture,source,fail

AID='8c091e60-8572-4d67-846d-3fd650edc75b'


@pytest.mark.parametrize('cid',profiles())
def test_registered_rules_are_used_by_main_graph_and_citations_survive(cid,monkeypatch):
    p=fixture(cid,AID)
    def collect(state):
        return {**state,'collected_evidences':[source(p)],'deterministic_rule':{}}
    monkeypatch.setattr(graph,'node_collect',collect)
    state=dict(control_id=cid,control_name=cid,objective='Synthetic records',assessment_id=AID,
      collected_evidences=[],deterministic_rule={},company_evaluation={},source_mode='structured_lab',
      compliance_status='',confidence=0.0,rationale='',audit_trail=[],proposed_evidence_ids=[],validated_evidence_ids=[])
    # Frozen dates are fixtures; runtime date is controlled without changing the oracle.
    import agent_core.control_matrix as matrix
    original=matrix.evaluate
    from test_control_matrix import NOW
    monkeypatch.setattr(matrix,'evaluate',lambda *a,**k:original(*a,**k,now=NOW))
    compiled=graph.build_iso_agent_graph()
    result=compiled.invoke(state)
    assert result['compliance_status']=='Compliant'
    assert result['validated_evidence_ids']==['source-01']
    reports=[json.loads(x[len(TRACE):]) for x in result['audit_trail'] if x.startswith(TRACE)]
    assert reports and reports[-1]['control_id']==cid
    assert all(r['observations'][0]['fields'] for r in reports[-1]['criteria'])
    bad=deepcopy(p)
    for rule in profiles()[cid]['checks']:fail(bad,rule)
    p.clear();p.update(bad)
    assert compiled.invoke(state)['compliance_status']=='Non-Compliant'


@pytest.mark.parametrize('cid',['A.6.2','A.7.2','A.8.28'])
def test_main_graph_keeps_mixed_uninterpreted_sources_for_human_review(cid,monkeypatch):
    p=fixture(cid,AID)
    monkeypatch.setattr(graph,'node_collect',lambda state:{**state,
        'collected_evidences':[source(p),dict(evidence_id='separate-original',content='Separate unreviewed operational source.')],
        'deterministic_rule':{}})
    import agent_core.control_matrix as matrix
    from test_control_matrix import NOW
    original=matrix.evaluate
    monkeypatch.setattr(matrix,'evaluate',lambda *a,**k:original(*a,**k,now=NOW))
    state=dict(control_id=cid,control_name=cid,objective='Synthetic mixed sources',assessment_id=AID,
        collected_evidences=[],deterministic_rule={},company_evaluation={},source_mode='structured_lab',
        compliance_status='',confidence=0.0,rationale='',audit_trail=[],proposed_evidence_ids=[],validated_evidence_ids=[])
    result=graph.build_iso_agent_graph().invoke(state)
    assert result['compliance_status']=='Insufficient Evidence'
    assert result['control_record_report']['uninterpreted_source_ids']==['separate-original']
