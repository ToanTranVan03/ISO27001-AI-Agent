from agent_core.a88_lab_decision import decide, decide_after_receipt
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


@pytest.mark.parametrize('version, measured_hash, approved_hash, status, decision', [
    ('1.1.0', 'a'*64, 'a'*64, 'VERIFIED_MET', 'REQUEST_REVIEW'),
    ('1.1.0', 'a'*64, 'b'*64, 'VERIFIED_NOT_MET', 'CHECK_CONFLICT'),
    ('1.1.0', 'a'*64, None, 'VERIFIED_MET', 'CHECK_CONFLICT'),
    ('1.1.0', 'a'*64, 'a'*64, 'VERIFIED_NOT_MET', 'CHECK_CONFLICT'),
    ('1.0.0', 'a'*64, 'b'*64, 'VERIFIED_NOT_MET', 'KEEP_OPEN'),
])
def test_saved_receipt_requires_matching_approved_artifact(version, measured_hash, approved_hash, status, decision):
    receipt = dict(after={**SOURCE, 'version': version, 'sha256': measured_hash},
                   plan={'candidate_sha256': approved_hash}, status=status, execution={'status': 'SUCCEEDED'})
    assert decide_after_receipt(BINDING, receipt, 'new')['decision'] == decision
