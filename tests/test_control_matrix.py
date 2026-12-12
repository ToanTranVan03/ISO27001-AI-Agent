from copy import deepcopy
from datetime import datetime,timezone
import json
import pytest
from agent_core.control_matrix import VERSION,evaluate,profiles

NOW=datetime(2026,12,12,tzinfo=timezone.utc)


def fixture(cid,aid='test-campaign'):
    p=dict(protocol='control-record-evidence-v1',rules_version=VERSION,assessment_id=aid,
        control_id=cid,target_id='lab-scope-01',observed_at='2026-12-11T00:00:00+00:00',
        valid_until='2026-12-13T00:00:00+00:00',origin_reference='Synthetic lab records only',
        policy_version='research-example-v1',is_synthetic=True,facts={},policy={})
    for rule in profiles()[cid]['checks']:
        op=rule['op'];left=right=['record-01']
        if op in ('max','min'):left=right=5
        if op=='equal':left=right='version-or-digest-01'
        if op in ('before','fresh'):left='2026-12-11T00:00:00+00:00';right='2026-12-13T00:00:00+00:00'
        p['facts'][rule['left']]=left
        (p['policy'] if rule['policy'] else p['facts'])[rule['right']]=right
    return p


def source(p,eid='source-01'):return dict(evidence_id=eid,content=json.dumps(p))


def fail(p,rule):
    op=rule['op'];left=rule['left']
    if op in ('subset','same_set'):p['facts'][left]=['unauthorized-'+left]
    elif op=='max':p['facts'][left]=999
    elif op=='min':p['facts'][left]=0
    elif op=='equal':p['facts'][left]='wrong-version-or-digest'
    else:p['facts'][left]='2026-12-14T00:00:00+00:00'


@pytest.mark.parametrize('cid',profiles())
def test_six_outcomes_for_each_control(cid):
    p=fixture(cid);run=lambda items,**kw:evaluate(cid,items,'test-campaign',now=NOW,**kw)
    assert run([source(p)])['conclusion']=='Compliant'
    bad=deepcopy(p)
    for r in profiles()[cid]['checks']:fail(bad,r)
    assert run([source(bad)])['conclusion']=='Non-Compliant'
    partial=deepcopy(p);first=profiles()[cid]['checks'][0]
    if first['op'] in ('subset','same_set'):partial['facts'][first['right']]=[]
    else:fail(partial,first)
    assert run([source(partial)])['conclusion']=='Partially Compliant'
    missing=deepcopy(p);missing['facts'].pop(profiles()[cid]['checks'][0]['left'])
    assert run([source(missing)])['conclusion']=='Insufficient Evidence'
    assert run([source(p),source(bad,'conflicting')])['conclusion']=='Insufficient Evidence'
    p['applicable']=False
    assert run([source(p)])['conclusion']=='Compliant'
    assert run([source(p)],decision=dict(applicable=False,recorded_by='authorized-test-owner',reason='Explicit research scope'))['conclusion']=='Not Applicable'


@pytest.mark.parametrize('field,value',[('assessment_id','other'),('control_id','A.8.99'),
 ('valid_until','2026-12-11T00:00:00+00:00'),('observed_at','2026-12-14T00:00:00+00:00'),
 ('policy_version',''),('is_synthetic','false')])
def test_invalid_binding_or_time_stays_unknown(field,value):
    p=fixture('A.7.2');p[field]=value
    assert evaluate('A.7.2',[source(p)],'test-campaign',now=NOW)['conclusion']=='Insufficient Evidence'
