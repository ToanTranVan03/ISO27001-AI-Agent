import json,os
from contextlib import contextmanager
import pytest
import run_isolated_acceptance as runner


@pytest.fixture
def receipt(tmp_path,monkeypatch):
    monkeypatch.setattr(runner,'ROOT',tmp_path)
    for key in ('DATABASE_URL','ISO_SOURCE_DBNAME','ISO_ISOLATED_DIRECTORY','ISO_ISOLATED_PORT','ISO_ISOLATED_TEST','ISO_CLEAN_DEMO','ISO_A88_REACT_LIVE_READS','ISO_A819_REACT_LIVE_READS','ISO_MFA_DEMO_ENABLED','OLLAMA_MODEL','OLLAMA_HOST','INITIAL_ADMIN_USERNAME','INITIAL_ADMIN_PASSWORD'):
        monkeypatch.setenv(key,os.environ.get(key,''))
    monkeypatch.setenv('DATABASE_URL','host=127.0.0.1 dbname=main')
    folder=tmp_path/'work';folder.mkdir();name='iso_acceptance_123456789abc';(folder/name).mkdir()
    data=dict(passed=True,test_data_only=True,database_dropped=False,database=name,
        retained_record_matrix=dict(port=55512,url='http://127.0.0.1:55512/#view=scope56&assessment=7f7c009b-bdcd-5b33-934e-15251ad2c976&control=A.6.3&job=11111111-2222-4333-8444-555555555555'))
    path=folder/'receipt.json';path.write_text(json.dumps(data));return path,data


def install(monkeypatch,exists=True,running=0):
    calls=[]
    class Connection:
        def execute(self,query,args=()):calls.append((query,args));self.query=query;return self
        def fetchone(self):return (running,) if 'COUNT(*)' in self.query else (1,) if exists else None
    @contextmanager
    def connect(*a,**kw):
        assert 'read_only=on' in kw['options'];yield Connection()
    monkeypatch.setattr(runner.psycopg,'connect',connect);return calls


def test_resume_only_reads_same_completed_lab_job(receipt,monkeypatch):
    path,_=receipt;calls=install(monkeypatch);served=[];monkeypatch.setattr(runner,'serve',lambda:served.append(True))
    assert runner.resume_record_handoff(path)==0 and served==[True]
    assert all(query.startswith('SELECT') for query,_ in calls)
    assert os.environ['ISO_CLEAN_DEMO']=='0' and os.environ['ISO_A88_REACT_LIVE_READS']=='0'


@pytest.mark.parametrize('change',[{'passed':False},{'database_dropped':True},{'test_data_only':False},{'database':'main'}])
def test_invalid_record_receipt_cannot_resume(receipt,change):
    path,data=receipt;data.update(change);path.write_text(json.dumps(data))
    with pytest.raises(ValueError):runner.resume_record_handoff(path)


@pytest.mark.parametrize('exists,running',[(False,0),(True,1)])
def test_wrong_or_running_job_blocks_restart(receipt,monkeypatch,exists,running):
    install(monkeypatch,exists,running)
    with pytest.raises(ValueError):runner.resume_record_handoff(receipt[0])
