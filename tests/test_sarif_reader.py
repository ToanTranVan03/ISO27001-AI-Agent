from copy import deepcopy
from hashlib import sha256
import json
import pytest
from evidence_collectors.sarif_reader import read_sarif
from tests.test_technical_sources import load
from agent_core.technical_sources import evaluate
from scripts.technical_source_fixtures import create
from scripts.training_source_fixtures import AID


@pytest.mark.parametrize('mode,expected', [('clean','Compliant'),('high','Partially Compliant'),('missing','Insufficient Evidence'),('error','Insufficient Evidence'),('conflict','Insufficient Evidence')])
def test_sarif_through_uploaded_sources_and_policy(tmp_path,mode,expected):
    cid='A.8.28'
    tmp_path=tmp_path/'sources'
    create(cid,AID,tmp_path,'complete',42)
    path=tmp_path/'configuration-export.json'
    doc=json.loads(path.read_text(encoding="utf8"))
    row=doc['records'][0]
    row.pop('sast')
    run=dict(tool={'driver':{'name':'synthetic-sast'}},invocations=[{'executionSuccessful':True}],results=[])
    if mode=='high':run['results']=[{'ruleId':'TEST','properties':{'severity':'high'}}]
    if mode=='missing':run.pop('results')
    if mode=='error':run['invocations'][0]['executionSuccessful']=False
    if mode=='conflict':row['sast']={'status':'completed','issues':[]}
    row['sarif']={'version':'2.1.0','runs':[run]}
    path.write_text(json.dumps(doc),encoding='utf8')
    policy_path=tmp_path/'policy.json'
    policy=json.loads(policy_path.read_text(encoding="utf8"))
    policy['sources']['configuration_export']=sha256(path.read_bytes()).hexdigest()
    policy_path.write_text(json.dumps(policy),encoding='utf8')
    assert evaluate(cid,load(tmp_path,cid),AID)['conclusion']==expected


def test_wrong_asset_and_unknown_severity_fail_closed():
    run=dict(tool={'driver':{'name':'test'}},invocations=[{'executionSuccessful':True}],results=[{}])
    doc={'asset_id':'a','sarif':{'version':'2.1.0','runs':[run]}}
    original=deepcopy(doc)
    with pytest.raises(ValueError):read_sarif(doc,'b')
    with pytest.raises(ValueError):read_sarif(doc,'a')
    assert doc==original

