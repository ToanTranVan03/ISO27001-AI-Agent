from io import BytesIO,StringIO
import csv,json,random
import pytest
from evidence_collectors.source_intake import prepare,controls
from agent_core.training_sources import evaluate

from scripts.training_source_fixtures import AID,fixture




@pytest.mark.parametrize('case,expected',[('complete','Compliant'),('missing','Insufficient Evidence'),('overclaim','Insufficient Evidence'),
 ('duplicate','Insufficient Evidence'),('expired','Insufficient Evidence'),('wrong_period','Insufficient Evidence'),('failed','Partially Compliant')])
def test_real_xlsx_csv_policy_join(case,expected):
    sources,absent=fixture(case);result=evaluate(sources,AID)
    assert result['conclusion']==expected and result['total_subjects']==50
    if case in ('missing','overclaim'):
        assert {r['subject_id'] for r in result['subjects'] if r['conclusion']=='Insufficient Evidence'}==absent
    if case=='overclaim':assert any('tổng hợp' in x for x in result['issues'])
    if case=='failed':assert result['counts']['Non-Compliant']==1
    assert all(r['evidence'][0]['locations']['employee_id']['sheet']=='Employees' for r in result['subjects'])


def test_random_identity_order_and_repair():
    for seed in (53,88,123):
        before,absent=fixture('missing',seed);after,_=fixture('complete',seed)
        assert {r['subject_id'] for r in evaluate(before,AID)['subjects'] if r['conclusion']=='Insufficient Evidence'}==absent
        assert evaluate(after,AID)['conclusion']=='Compliant'


def test_wrong_period_and_duplicates_retain_excluded_row_citations():
    for case in ('duplicate','wrong_period'):
        result=evaluate(fixture(case)[0],AID)
        problem=next(s for s in result['subjects'] if s['conclusion']=='Insufficient Evidence')
        assert len(problem['evidence'])>=2
        assert 'period' in problem['evidence'][-1]['locations']


def test_unmapped_extra_document_is_not_silently_ignored():
    sources,_=fixture()
    sources.append(dict(evidence_id='unmapped',content=json.dumps({'content':'An unreviewed policy document contradicting an approval.'})))
    assert evaluate(sources,AID)['conclusion']=='Insufficient Evidence'


def test_verify_blocks_successful_summary_with_incomplete_subject_details():
    from agent_core.graph_builder import node_verify
    report=evaluate(fixture()[0],AID);report['subjects'].pop()
    state=dict(control_record_report=report,compliance_status='Compliant',audit_trail=[],
        collected_evidences=[dict(evidence_id=e) for e in report['evidence_ids']],proposed_evidence_ids=report['evidence_ids'])
    result=node_verify(state)
    assert result['compliance_status']=='Insufficient Evidence'
    assert 'VERIFY TRAINING SOURCE TOTALS BLOCKED' in result['audit_trail']
    saved=json.loads(next(e for e in reversed(result['audit_trail']) if e.startswith('CONTROL CRITERIA REPORT ')).removeprefix('CONTROL CRITERIA REPORT '))
    assert saved['conclusion']==result['compliance_status']


def test_vietnamese_headers_map_to_real_cells_without_filename_rules():
    sources,missing=fixture('missing',vietnamese=True)
    result=evaluate(sources,AID)
    assert result['total_subjects']==50
    assert {s['subject_id'] for s in result['subjects'] if s['conclusion']=='Insufficient Evidence'}==missing


def test_append_only_three_missing_records_repairs_without_duplicates():
    before,absent=fixture('missing',101)
    supplement,_=fixture('repair',101)
    result=evaluate(before+[supplement[1]],AID)
    assert result['counts']=={'Compliant':50}
    assert len(absent)==3 and not result['issues']
    assert result['policy_reference']['minimum_score']==80
    assert all(s['reasons'] for s in result['subjects'])
