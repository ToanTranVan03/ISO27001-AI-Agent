from copy import deepcopy
import pytest
from backend.remediation_revision import status,request_review,check_action_scope
from tests.test_remediation import case,move


def revision_case():
    c,d,aid=case()
    d.update(rubric_sha256='old',context_snapshot={'version':1})
    d['actions'][0].update(state='AWAITING_VERIFICATION',assignee='operator',submitted_token='before')
    c['review_token']='after'
    return c,d,aid


def test_stale_return_preserves_baseline_tokens_and_decisions():
    c,d,aid=revision_case();old=deepcopy(d)
    state=status(d,c,{'rubric_sha256':'new'},1)
    assert state['rubric_changed'] and state['submitted_changed']
    updated=request_review(d,aid,'reviewer','verifier','Request current source review',state)
    assert updated['actions'][0]['state']=='NEEDS_INFORMATION'
    assert updated['baseline']==old['baseline']
    assert updated['rubric_sha256']=='old' and updated['actions'][0]['submitted_token']=='before'
    assert updated['actions'][0]['verifications']==[] and d==old
    assert request_review(updated,aid,'reviewer','verifier','Repeated valid review request',state)==updated


@pytest.mark.parametrize('actor,role',[('operator','verifier'),('other','operator'),('helper','verifier')])
def test_revision_cannot_be_requested_by_executor_or_unprivileged(actor,role):
    c,d,aid=revision_case();d['actions'][0]['collaborator_ids']=['helper']
    with pytest.raises(PermissionError):request_review(d,aid,actor,role,'Cannot sign own work',status(d,c,{'rubric_sha256':'new'},1))


def test_local_rubric_keeps_unrelated_global_changes_separate():
    c,d,_=revision_case();d['control_rubric_sha256']='same';c['control_rubric_sha256']='same'
    result=status(d,c,{'rubric_sha256':'new'},2)
    assert not result['rubric_changed'] and result['context_changed']
    c['pass_criteria']=['Changed criterion']
    assert status(d,c,{'rubric_sha256':'new'},1)['criteria_changed']


def contract():
    facts=['asset','subject','before','after','measurement']
    return dict(kind='package',asset_id='container-1',subject='sample',before_value='1.0.0',expected_value='1.1.0',
                time_evidence_id='receipt',executed_at_pointer='/executed_at',measured_at_pointer='/measured_at',max_age_seconds=86400,
                checks=[dict(fact=f,evidence_id='receipt',pointer='/'+f) for f in facts])


def original():
    from datetime import datetime,timezone
    at=datetime.now(timezone.utc).isoformat()
    return dict(asset='container-1',subject='sample',before='1.0.0',after='1.1.0',measurement=True,executed_at=at,measured_at=at)


@pytest.mark.parametrize('key,value',[('asset','wrong'),('subject','different'),('after','1.0.0'),('measurement',False),('measurement',1)])
def test_wrong_target_version_or_tool_success_alone_never_verifies(key,value):
    raw=original();raw[key]=value
    with pytest.raises(ValueError):check_action_scope(contract(),[dict(evidence_id='receipt',sha256_hash='hash')],lambda _:raw)


def test_scoped_verification_does_not_promote_control_and_needs_server_measurements():
    c,d,aid=case();item=d['actions'][0]
    item.update(state='AWAITING_VERIFICATION',assignee='operator',submitted_token='before',verification_scope=contract())
    with pytest.raises(ValueError):move(d,aid,'verify',c,outcome='accepted')
    observations=check_action_scope(contract(),[dict(evidence_id='receipt',sha256_hash='hash')],lambda _:original())
    from backend.remediation_revision import fingerprint
    item['approved_scope_hash']=fingerprint(contract())
    result=move(d,aid,'verify',c,outcome='accepted',_scope_observations=observations)
    assert result['actions'][0]['state']=='VERIFIED' and c['conclusion']=='Non-Compliant'
    assert result['actions'][0]['verifications'][0]['scope_only']


@pytest.mark.parametrize('change',['missing','duplicate','pointer','unusable'])
def test_incomplete_or_unreadable_measurements_fail_closed(change):
    plan=contract();evidence=[dict(evidence_id='receipt',sha256_hash='hash')]
    if change=='missing':plan['checks'].pop()
    if change=='duplicate':plan['checks'][-1]=plan['checks'][0]
    if change=='pointer':plan['checks'][0]['pointer']='/missing'
    if change=='unusable':evidence[0]['source_quality']={'usable':False}
    with pytest.raises(ValueError):check_action_scope(plan,evidence,lambda _:original())


@pytest.mark.parametrize('mode',['expired','future','naive','before_execution','missing_time'])
def test_old_future_or_unordered_readback_never_verifies(mode):
    from datetime import datetime,timezone,timedelta
    raw=original();at=datetime.now(timezone.utc)
    if mode=='expired':raw.update(executed_at=(at-timedelta(days=3)).isoformat(),measured_at=(at-timedelta(days=2)).isoformat())
    if mode=='future':raw['measured_at']=(at+timedelta(days=1)).isoformat()
    if mode=='naive':raw['measured_at']='2026-12-13T12:00:00'
    if mode=='before_execution':raw['measured_at']=(at-timedelta(seconds=5)).isoformat()
    if mode=='missing_time':raw.pop('measured_at')
    with pytest.raises(ValueError):check_action_scope(contract(),[dict(evidence_id='receipt',sha256_hash='hash')],lambda _:raw)


def test_conflicting_attached_receipts_cannot_be_cherry_picked():
    evidence=[dict(evidence_id='receipt',sha256_hash='hash'),dict(evidence_id='conflict',sha256_hash='second')]
    def read(source):
        raw=original()
        if source['evidence_id']=='conflict':raw['after']='1.0.0'
        return raw
    with pytest.raises(ValueError,match='mâu thuẫn'):check_action_scope(contract(),evidence,read)


def test_finding_keeps_snapshot_identifiers_without_rewriting_on_review():
    from backend.remediation import finding
    c,_,_=case();c.update(latest_evaluation_id=17,assessment_state='evaluated',company_snapshot_hash='snapshot-before')
    d=finding(c,'Snapshot provenance test','Synthetic lab','Not confirmed','unconfirmed')
    d.update(rubric_sha256='current',context_snapshot={'version':1})
    c.update(latest_evaluation_id=18,company_snapshot_hash='snapshot-after')
    result=status(d,c,{'rubric_sha256':'current'},1)
    assert result['old_snapshot_identity']['latest_evaluation_id']==17
    assert result['current_snapshot_identity']['latest_evaluation_id']==18
    assert d['baseline']['snapshot_identity']['company_snapshot_hash']=='snapshot-before'


@pytest.mark.parametrize('mode,allowed',[('ancestor',True),('baseline',True),('no_scope',False),('not_approved',False),('changed_hash',False),('other_source',False),('reference_only',False)])
def test_baseline_reaccept_is_explicitly_scoped_and_never_promotes_references(mode,allowed):
    from backend.remediation_revision import reuse_origin,fingerprint
    source=dict(evidence_id='receipt',sha256_hash='hash')
    doc={'baseline':{'evidence':[dict(source)]}}
    previous={'actions':[{'evidence':[],'reference_files':[dict(source)]}]}
    item={'verification_scope':contract(),'approved_scope_hash':fingerprint(contract())}
    if mode=='ancestor':previous['actions'][0]['evidence']=[dict(source)]
    if mode=='no_scope':item.pop('verification_scope')
    if mode=='not_approved':item['approved_scope_hash']='old'
    if mode=='changed_hash':source['sha256_hash']='different'
    if mode=='other_source':source['evidence_id']='outside'
    if mode=='reference_only':doc['baseline']['evidence']=[]
    if allowed:assert reuse_origin(doc,previous,source,item) in ('PREDECESSOR_ACTION_EVIDENCE','APPROVED_SCOPED_BASELINE_OBSERVATION')
    else:
        with pytest.raises(ValueError):reuse_origin(doc,previous,source,item)
