import json
import pytest
from scripts.new_domain_source_fixtures import create
from scripts.training_source_fixtures import AID
from evidence_collectors.source_intake import prepare,controls


@pytest.mark.parametrize('cid',['A.7.4','A.8.19'])
@pytest.mark.parametrize('case,expected',[('complete','Compliant'),('bad','Partially Compliant'),('missing','Insufficient Evidence')])
def test_new_domain_layouts_keep_scope_and_original_coordinates(tmp_path,cid,case,expected):
    folder=tmp_path/'new';create(cid,AID,folder,case,seed=713)
    from agent_core.graph_builder import node_evaluate,node_verify
    kind=next(c for c in controls() if c['control_id']==cid)['expected_evidence_types'][0];sources=[]
    for path in folder.iterdir():
        item=prepare(AID,cid,path.name,path.read_bytes(),kind,'COSMOS synthetic source export');sources.append(dict(evidence_id=item['evidence_id'],content=item['extracted_text']))
    state=node_verify(node_evaluate(dict(control_id=cid,assessment_id=AID,collected_evidences=sources,audit_trail=[])))
    assert state['compliance_status']==expected
    assert json.loads(next(s['content'] for s in sources if json.loads(s['content'])['file']=='policy.json'))['file']=='policy.json'
