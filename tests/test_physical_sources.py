import pytest
from agent_core.physical_sources import CONTROLS,evaluate
from scripts.physical_source_fixtures import create
from evidence_collectors.source_intake import prepare,controls
from scripts.training_source_fixtures import AID
import json
from hashlib import sha256


@pytest.mark.parametrize('cid',CONTROLS)
@pytest.mark.parametrize('case,expected',[('complete','Compliant'),('bad','Partially Compliant'),('missing','Insufficient Evidence')])
def test_physical_records_match_domain_checks_without_claiming_a_site_visit(tmp_path,cid,case,expected):
    folder=tmp_path/'input';create(cid,AID,folder,case)
    kind=next(c for c in controls() if c['control_id']==cid)['expected_evidence_types'][0];sources=[]
    for path in folder.iterdir():
        item=prepare(AID,cid,path.name,path.read_bytes(),kind,'DỮ LIỆU THỬ · physical inspection records')
        sources.append(dict(evidence_id=item['evidence_id'],content=item['extracted_text']))
    result=evaluate(cid,sources,AID)
    assert result['conclusion']==expected and result['total_subjects']==3
    assert result['synthetic'] is True and all(s['evidence'] for s in result['subjects'])


@pytest.mark.parametrize('cid,field,value',[('A.7.4','recording_from','2027-01-01T00:00:00+07:00'),('A.7.8','physical_location',''),('A.7.10','media_serial',''),('A.7.5','temperature_c','NaN')])
def test_invalid_physical_readings_are_unknown_not_a_pass(tmp_path,cid,field,value):
    import csv
    folder=tmp_path/'input';create(cid,AID,folder,'complete')
    path=folder/'inspections.csv'
    with path.open(encoding='utf-8',newline='') as handle:rows=list(csv.DictReader(handle))
    rows[0][field]=value
    with path.open('w',encoding='utf-8',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    policy_path=folder/'policy.json';policy=json.loads(policy_path.read_text(encoding='utf-8'));policy['sources']['inspections']=sha256(path.read_bytes()).hexdigest();policy_path.write_text(json.dumps(policy),encoding='utf-8')
    kind=next(c for c in controls() if c['control_id']==cid)['expected_evidence_types'][0];sources=[]
    for file in folder.iterdir():
        item=prepare(AID,cid,file.name,file.read_bytes(),kind,'Synthetic inspection regression');sources.append(dict(evidence_id=item['evidence_id'],content=item['extracted_text']))
    assert evaluate(cid,sources,AID)['subjects'][0]['conclusion']!='Compliant'
