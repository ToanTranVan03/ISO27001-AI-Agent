import json
from hashlib import sha256
import pytest
from scripts.training_awareness_fixtures import create
from scripts.training_source_fixtures import AID
from agent_core.training_sources import evaluate
from evidence_collectors.source_intake import prepare,controls


def load(folder):
    kind=next(c for c in controls() if c['control_id']=='A.6.3')['expected_evidence_types'][0];sources=[]
    for path in folder.iterdir():
        item=prepare(AID,'A.6.3',path.name,path.read_bytes(),kind,'Synthetic awareness records, not expert labels');sources.append(dict(evidence_id=item['evidence_id'],content=item['extracted_text']))
    return sources


@pytest.mark.parametrize('case,expected',[('complete','Compliant'),('bad','Insufficient Evidence'),('missing','Insufficient Evidence')])
def test_question_paper_and_original_submissions_join_training(tmp_path,case,expected):
    folder=tmp_path/'input';create('A.6.3',AID,folder,case)
    result=evaluate(load(folder),AID)
    assert result['protocol']=='training-awareness-source-join-v2' and result['conclusion']==expected
    assert len(result['criteria'])==2 and len(result['subjects'])==50
    assert result['criteria'][1]['conclusion']==('Insufficient Evidence' if case=='bad' else 'Compliant')
    assert any(e.get('file')=='question-paper.docx' for e in result['subjects'][-1]['evidence'])


def test_register_hash_not_receipt_hash_and_wrong_period_fails_closed(tmp_path):
    folder=tmp_path/'input';create('A.6.3',AID,folder)
    registry_path=folder/'quiz-register.json';data=json.loads(registry_path.read_text());data['period']='2025';registry_path.write_text(json.dumps(data))
    result=evaluate(load(folder),AID)
    assert result['conclusion']=='Insufficient Evidence'
    assert result['criteria'][0]['conclusion']=='Compliant' and result['criteria'][1]['conclusion']=='Insufficient Evidence'
    assert sha256(registry_path.read_bytes()).hexdigest()!=data['sources']['question_paper']


def test_verify_and_missing_original_question_paper_keep_separate_criteria(tmp_path):
    from agent_core.graph_builder import node_evaluate,node_verify
    folder=tmp_path/'input';create('A.6.3',AID,folder);(folder/'question-paper.docx').unlink()
    sources=load(folder);result=node_verify(node_evaluate(dict(control_id='A.6.3',assessment_id=AID,collected_evidences=sources,audit_trail=[])))
    detail=result['control_record_report']
    assert result['compliance_status']=='Insufficient Evidence'
    assert detail['criteria'][0]['conclusion']=='Compliant' and detail['criteria'][1]['conclusion']=='Insufficient Evidence'
    assert all(s['criterion_results'][1]['conclusion']=='Insufficient Evidence' for s in detail['subjects'])


def test_duplicate_submissions_are_not_counted_as_another_employee(tmp_path):
    import csv
    folder=tmp_path/'input';create('A.6.3',AID,folder);path=folder/'quiz-responses.csv'
    with path.open(encoding='utf-8',newline='') as handle:rows=list(csv.DictReader(handle))
    rows.append(rows[0].copy())
    with path.open('w',encoding='utf-8',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    registry_path=folder/'quiz-register.json';data=json.loads(registry_path.read_text());data['sources']['responses']=sha256(path.read_bytes()).hexdigest();registry_path.write_text(json.dumps(data))
    result=evaluate(load(folder),AID)
    assert result['total_subjects']==50 and result['counts']['Insufficient Evidence']==1


def test_docx_tables_keep_separate_headers_and_original_table_locations():
    from io import BytesIO
    from docx import Document
    from agent_core.training_sources import table
    document=Document()
    for header,value in [('question_id','Q01'),('zone_id','ZONE-A')]:
        grid=document.add_table(rows=2,cols=1);grid.cell(0,0).text=header;grid.cell(1,0).text=value
    output=BytesIO();document.save(output)
    kind=next(c for c in controls() if c['control_id']=='A.6.3')['expected_evidence_types'][0]
    wrapper=json.loads(prepare(AID,'A.6.3','two-tables.docx',output.getvalue(),kind,'Synthetic table parser regression')['extracted_text'])
    rows=table(wrapper)
    assert rows[0][0]=={'question_id':'Q01'} and rows[1][0]=={'zone_id':'ZONE-A'}
    assert rows[0][1]['question_id']['table']==1 and rows[1][1]['zone_id']['table']==2


def test_large_location_envelope_is_not_mistaken_for_oversized_record_packet(tmp_path):
    from agent_core.control_matrix import unpack
    folder=tmp_path/'input';create('A.6.3',AID,folder)
    source=next(s for s in load(folder) if json.loads(s['content'])['file']=='quiz-responses.csv')
    assert len(source['content'])>100000
    assert unpack(source) is None
    with pytest.raises(ValueError,match='quá lớn'):unpack({'content':json.dumps(dict(protocol='control-record-evidence-v1',padding='x'*100000))})
    with pytest.raises(ValueError,match='quá lớn'):unpack({'content':'x'*100001})
