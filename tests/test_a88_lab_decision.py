from agent_core.a88_lab_decision import decide
from lab_a8.software_update_demo import run_demo
import pytest

BINDING=dict(environment_id='synthetic:linux_lab',application='iso-demo-inventory',
             system='Linux',baseline_version='1.0.0')
SOURCE=dict(application='iso-demo-inventory',platform='Linux',health='ok',sha256='a'*64)


@pytest.mark.parametrize('version,expected', [('1.1.0','REQUEST_REVIEW'),('1.0.0','KEEP_OPEN')])
def test_decision_changes_with_new_measurement(version,expected):
    assert decide(BINDING,{**SOURCE,'version':version},stage='after',evidence_id='new')['decision']==expected


def test_missing_conflict_and_execution_failure_stay_open():
    assert decide(BINDING,None,stage='after',execution='SUCCEEDED')['decision']=='COLLECT_EVIDENCE'
    assert decide(BINDING,None,stage='after',execution='FAILED')['decision']=='CHECK_EXECUTION'
    sample={**SOURCE,'version':'1.1.0'}
    assert decide(BINDING,sample,stage='after',evidence_id='new',expected_hash='b'*64)['decision']=='CHECK_CONFLICT'
    assert decide(BINDING,{**sample,'platform':'Windows'},stage='after',evidence_id='new')['decision']=='CHECK_CONFLICT'


def test_proposal_before_and_false_success_after():
    before=decide(BINDING,{**SOURCE,'version':'1.0.0'},stage='before',evidence_id='baseline')
    assert before['operation']=='replace_disposable_application'
    receipt=run_demo(lambda *_:'synthetic approval',lambda *_:None)
    binding={**BINDING,'system':receipt['before']['platform']}
    after=decide(binding,receipt['after'],stage='after',evidence_id='remeasure',
                 execution=receipt['execution']['status'])
    assert after['decision']=='KEEP_OPEN' and after['operation'] is None
