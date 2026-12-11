import json
from pathlib import Path
from contextlib import contextmanager
import pytest
import run_isolated_acceptance as runner

@pytest.fixture
def retained(tmp_path,monkeypatch):
    monkeypatch.setattr(runner,'ROOT',tmp_path)
    import os
    for key in ('ISO_SOURCE_DBNAME','ISO_ISOLATED_DIRECTORY','ISO_ISOLATED_PORT','ISO_TRAINING_SEMANTIC_MODEL','ISO_A88_REACT_LIVE_READS','ISO_A819_REACT_LIVE_READS','ISO_MFA_DEMO_ENABLED','ISO_CLEAN_DEMO'):
        monkeypatch.setenv(key,os.environ.get(key,''))
    root=tmp_path/'work';root.mkdir();name='iso_acceptance_123456789abc';(root/name).mkdir()
    p=root/'receipt.json'
    doc={'passed':True,'test_data_only':True,'database_dropped':False,'database':name,'retained_training':{'port':54166,'url':'http://127.0.0.1:54166/#view=company&assessment=7178c606-6450-43e4-a047-c3b7a95d95d3&employeeRequest=03f7cc15-c723-4587-b0d9-4090e35be9fa'}}
    p.write_text(json.dumps(doc));monkeypatch.setenv('DATABASE_URL','host=127.0.0.1 dbname=main')
    return p,doc

def install_db(monkeypatch,row):
    class Connection:
        def execute(self,sql,args):
            assert sql.startswith('SELECT document') and len(args)==2
            return self
        def fetchone(self):return row
    @contextmanager
    def connect(*a,**kw):
        assert 'read_only=on' in kw['options']
        yield Connection()
    monkeypatch.setattr(runner.psycopg,'connect',connect)

def test_reopens_only_same_identity_without_seeding(retained,monkeypatch):
    p,_=retained;install_db(monkeypatch,({'kind':'training','guided_training':True},))
    called=[];monkeypatch.setattr(runner,'serve',lambda:called.append(True))
    assert runner.resume_training_handoff(p)==0 and called==[True]
    import os
    assert os.environ['ISO_TRAINING_SEMANTIC_MODEL']==''
    assert os.environ['ISO_A88_REACT_LIVE_READS']=='0'

@pytest.mark.parametrize('change',[{'passed':False},{'test_data_only':False},{'database_dropped':True},{'database':'main'}])
def test_rejects_unsafe_receipts(retained,change):
    p,doc=retained;doc.update(change);p.write_text(json.dumps(doc))
    with pytest.raises(ValueError):runner.resume_training_handoff(p)

def test_rejects_wrong_record(retained,monkeypatch):
    p,_=retained;install_db(monkeypatch,None)
    with pytest.raises(ValueError):runner.resume_training_handoff(p)

def test_rejects_nonlocal_database_and_external_path(retained,monkeypatch,tmp_path):
    p,doc=retained;monkeypatch.setenv('DATABASE_URL','host=example.invalid dbname=main')
    with pytest.raises(ValueError):runner.resume_training_handoff(p)
    outside=tmp_path/'outside.json';outside.write_text(json.dumps(doc))
    with pytest.raises(ValueError):runner.resume_training_handoff(outside)
