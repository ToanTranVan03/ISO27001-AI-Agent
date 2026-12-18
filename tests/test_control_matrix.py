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
        policy_version='research-example-v1',is_synthetic=True,facts={},policy={},
        policy_scope=dict(target_id='lab-scope-01',effective_at='2026-12-01T00:00:00+00:00',expires_at='2027-01-01T00:00:00+00:00'))
    for rule in profiles()[cid]['checks']:
        op=rule['op'];left=right=['record-01']
        if op in ('max','min'):left=right=5
        if op=='equal':left=right='a'*64 if 'sha256' in rule['left'] or 'sha256' in rule['right'] else 'version-01'
        if op in ('before','fresh'):left='2026-12-11T00:00:00+00:00';right='2026-12-13T00:00:00+00:00'
        p['facts'][rule['left']]=left
        (p['policy'] if rule['policy'] else p['facts'])[rule['right']]=right
    return p


def source(p,eid='source-01'):return dict(evidence_id=eid,content=json.dumps(p))


def test_matrix_export_distinguishes_conflict_from_missing_and_escapes_ids():
    from io import BytesIO
    from openpyxl import load_workbook
    from pypdf import PdfReader
    from backend.assessment_export import pdf, xlsx

    cid = next(c for c,p in profiles().items() if p['checks'][0]['op']=='subset')
    original = fixture(cid)
    other = deepcopy(original)
    key = profiles()[cid]['checks'][0]['left']
    other['facts'][key] = ['=1+1']
    detail = evaluate(cid,[source(original),source(other,'source-02')],'test-campaign',now=NOW)
    report = dict(control_record_report=detail)
    sheet = load_workbook(BytesIO(xlsx(report)))['Đối chiếu nguồn']
    assert sheet['B2'].value == sheet['B3'].value == 'Insufficient Evidence'
    assert sheet['G2'].value == 'Khớp' and sheet['G3'].value == 'Không khớp'
    assert sheet['H3'].data_type == 's' and sheet['H3'].value.startswith("'")
    text = ' '.join(p.extract_text() for p in PdfReader(BytesIO(pdf(report))).pages)
    assert 'source-02' in text and 'lab-scope-01' in text and 'facts.'+key in text
    del original['facts'][key]
    missing = evaluate(cid,[source(original)],'test-campaign',now=NOW)
    sheet = load_workbook(BytesIO(xlsx(dict(control_record_report=missing))))['Đối chiếu nguồn']
    assert sheet['G2'].value == 'Chưa đo' and sheet['I2'].value


def fail(p,rule):
    op=rule['op'];left=rule['left']
    if op in ('subset','same_set'):p['facts'][left]=['unauthorized-'+left]
    elif op=='max':p['facts'][left]=999
    elif op=='min':p['facts'][left]=0
    elif op=='equal':p['facts'][left]='b'*64 if 'sha256' in left or 'sha256' in rule['right'] else 'wrong-version'
    elif left=='screened_at':p['facts'][rule['right']]='2026-12-10T00:00:00+00:00'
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


def test_conflicting_measurements_remain_unknown_even_when_both_pass():
    a=fixture('A.8.6');b=deepcopy(a);b['facts']['peak_utilization_percent']=4
    assert evaluate('A.8.6',[source(a),source(b,'second')],'test-campaign',now=NOW)['conclusion']=='Insufficient Evidence'


def test_equal_invalid_hashes_cannot_pass():
    p=fixture('A.8.13');p['facts'].update(backup_content_sha256='bad',restored_content_sha256='bad')
    assert evaluate('A.8.13',[source(p)],'test-campaign',now=NOW)['conclusion']=='Insufficient Evidence'


def test_zero_remaining_access_needs_explicit_subject_scope():
    p=fixture('A.6.5');p['facts'].update(remaining_active_accounts=[],approved_retention_accounts=[])
    assert evaluate('A.6.5',[source(p)],'test-campaign',now=NOW)['conclusion']=='Insufficient Evidence'
    p['facts']['in_scope_subject_ids']=['terminated-person-01']
    assert evaluate('A.6.5',[source(p)],'test-campaign',now=NOW)['conclusion']=='Compliant'


def test_reading_nda_does_not_prove_signature():
    p=fixture('A.6.6');p['facts']['read_receipt_parties']=p['facts'].pop('nda_signatories')
    assert evaluate('A.6.6',[source(p)],'test-campaign',now=NOW)['conclusion']=='Insufficient Evidence'


def test_physical_rows_bind_site_asset_inspector_and_summary():
    p=fixture('A.7.2');p['record_rows']=[]
    for field,value in p['facts'].items():
        p['record_rows'].append(dict(record_id=field,field=field,value=value,target_id=p['target_id'],
          site_id='site-01',asset_id='door-01',inspection_id='inspection-01',confirmed_by='synthetic-inspector',
          observed_at=p['observed_at'],origin_reference='lab inspection record',recorded_by='synthetic-recorder'))
    assert evaluate('A.7.2',[source(p)],'test-campaign',now=NOW)['conclusion']=='Compliant'
    p['record_rows'][0].pop('confirmed_by')
    assert evaluate('A.7.2',[source(p)],'test-campaign',now=NOW)['conclusion']=='Insufficient Evidence'


@pytest.mark.parametrize('field,value',[('target_id','other-target'),('effective_at','2026-12-12T00:00:00+00:00'),
 ('expires_at','2026-12-11T00:00:00+00:00')])
def test_policy_must_cover_measurement_and_exact_target(field,value):
    p=fixture('A.8.19');p['policy_scope'][field]=value
    assert evaluate('A.8.19',[source(p)],'test-campaign',now=NOW)['conclusion']=='Insufficient Evidence'


def test_stale_key_rotation_is_not_a_fresh_record():
    p=fixture('A.8.24');p['facts']['key_rotation_due_at']='2026-12-10T00:00:00+00:00'
    p['facts']['key_rotated_at']='2026-12-09T00:00:00+00:00'
    assert evaluate('A.8.24',[source(p)],'test-campaign',now=NOW)['criteria'][1]['conclusion']=='Non-Compliant'


def test_a5_mvp_falls_through_to_existing_evaluator():
    for cid in ('A.5.9','A.5.11','A.5.16','A.5.18'):
        assert evaluate(cid,[],'test-campaign',now=NOW) is None


def test_structured_summary_cannot_silently_override_another_source():
    result=evaluate('A.8.19',[source(fixture('A.8.19')),
        dict(evidence_id='original-catalog',content='A separate catalog with unreviewed validity and approvals.')],
        'test-campaign',now=NOW)
    assert result['conclusion']=='Insufficient Evidence'
    assert result['uninterpreted_source_ids']==['original-catalog']
    assert 'original-catalog' in result['criteria'][0]['missing_evidence'][0]
