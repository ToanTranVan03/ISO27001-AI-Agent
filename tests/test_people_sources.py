import pytest
import json
from agent_core.people_sources import evaluate,ROLES
from scripts.people_source_fixtures import create
from evidence_collectors.source_intake import prepare,controls
from scripts.training_source_fixtures import AID


def sources(folder,cid):
    kind=next(c for c in controls() if c['control_id']==cid)['expected_evidence_types'][0]
    result=[]
    for p in folder.iterdir():
        item=prepare(AID,cid,p.name,p.read_bytes(),kind,'DỮ LIỆU THỬ · independent raw HR records')
        result.append(dict(evidence_id=item['evidence_id'],content=item['extracted_text']))
    return result


@pytest.mark.parametrize('cid',ROLES)
@pytest.mark.parametrize('case,expected',[('complete','Compliant'),('bad','Partially Compliant'),('missing','Insufficient Evidence')])
def test_hr_domain_records_are_read_joined_and_scoped(tmp_path,cid,case,expected):
    folder=tmp_path/'input';create(cid,AID,folder,case,seed=63,employment_started_at='2026-12-05T00:00:00+07:00')
    report=evaluate(cid,sources(folder,cid),AID)
    assert report['conclusion']==expected and report['total_subjects']==3
    assert all(s['reasons'] and s['evidence'] for s in report['subjects'])
    assert report['synthetic'] is True
    assert [c['description'] for c in report['criteria']]==next(c for c in controls() if c['control_id']==cid)['pass_criteria']
    assert all(len(s['criterion_results'])==2 for s in report['subjects'])


def test_security_clause_list_cannot_be_empty_to_pass_contract(tmp_path):
    folder=tmp_path/'input';create('A.6.2',AID,folder)
    path=folder/'policy.json';data=json.loads(path.read_text(encoding='utf-8'));data['required_security_phrases']=[];path.write_text(json.dumps(data),encoding='utf-8')
    assert evaluate('A.6.2',sources(folder,'A.6.2'),AID)['conclusion']=='Insufficient Evidence'


@pytest.mark.parametrize('cid',ROLES)
def test_native_people_mapper_is_used_by_main_graph(tmp_path,cid):
    from agent_core.graph_builder import node_evaluate,node_verify
    folder=tmp_path/'input';create(cid,AID,folder,employment_started_at='2026-12-05T00:00:00+07:00')
    outcome=node_verify(node_evaluate(dict(control_id=cid,assessment_id=AID,collected_evidences=sources(folder,cid),audit_trail=[])))
    assert outcome['compliance_status']=='Compliant'
    assert outcome['control_record_report']['protocol']=='people-source-join-v1'
    assert outcome['validated_evidence_ids']


def test_negated_clause_does_not_pass_a_substring_match(tmp_path):
    from docx import Document
    from hashlib import sha256
    folder=tmp_path/'input';create('A.6.2',AID,folder)
    path=folder/'template.docx';doc=Document(path);doc.paragraphs[-1].text='Không '+doc.paragraphs[-1].text;doc.save(path)
    policy_path=folder/'policy.json';policy=json.loads(policy_path.read_text(encoding='utf-8'));policy['sources']['template']=sha256(path.read_bytes()).hexdigest();policy_path.write_text(json.dumps(policy),encoding='utf-8')
    result=evaluate('A.6.2',sources(folder,'A.6.2'),AID)
    assert result['conclusion']=='Insufficient Evidence'
    assert any(e['file']=='template.docx' for e in result['subjects'][0]['evidence'])


def test_missing_record_includes_search_provenance_not_a_fabricated_row(tmp_path):
    folder=tmp_path/'input';create('A.6.1',AID,folder,'missing')
    result=evaluate('A.6.1',sources(folder,'A.6.1'),AID)
    unknown=next(s for s in result['subjects'] if s['conclusion']=='Insufficient Evidence')
    assert any(e['locations'].get('matched_rows')==0 for e in unknown['evidence'])


@pytest.mark.parametrize('cid',ROLES)
def test_out_of_scope_person_cannot_have_compliant_subject_rows(tmp_path,cid):
    import csv
    from hashlib import sha256
    folder=tmp_path/'input';create(cid,AID,folder);path=folder/'roster.csv'
    with path.open(encoding='utf-8',newline='') as handle:rows=list(csv.DictReader(handle))
    rows[0]['period']='2025-Q4'
    with path.open('w',encoding='utf-8',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    pp=folder/'policy.json';policy=json.loads(pp.read_text(encoding='utf-8'));policy['sources']['roster']=sha256(path.read_bytes()).hexdigest();pp.write_text(json.dumps(policy),encoding='utf-8')
    result=evaluate(cid,sources(folder,cid),AID)
    assert result['subjects'][0]['conclusion']=='Insufficient Evidence'
    assert all(r['conclusion']=='Insufficient Evidence' for r in result['subjects'][0]['criterion_results'])
