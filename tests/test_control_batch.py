import json
import pytest
from scripts.run_control_batch import run,API,source_key


class Fake:
    started=0
    status='SUCCEEDED'
    def control(self,cid):return {'evidence':[{'evidence_id':'e1','sha256_hash':'a'*64,'is_sample':False}]}
    def start(self,cid):self.started+=1;return {'job_id':'job1'}
    def job(self,jid):return {'status':self.status,'job_id':jid}
    def report(self,jid):return dict(control_id='A.6.2',assessment_id='lab',conclusion='Compliant',started_at='start',finished_at='end')


def manifest():return dict(synthetic=True,assessment_id='lab',controls=[dict(control_id='A.6.2',sources=[['e1','a'*64]])])


def test_resume_success_does_not_start_again(tmp_path):
    client=Fake();path=tmp_path/'checkpoint.json'
    assert run(client,manifest(),path)['remaining']==0
    assert run(client,manifest(),path)['remaining']==0 and client.started==1
    assert json.loads(path.read_text())['results']['A.6.2']['report_sha256']


def test_timeout_resumes_existing_job(tmp_path):
    client=Fake();client.status='RUNNING';path=tmp_path/'checkpoint.json'
    assert run(client,manifest(),path,timeout=0)['counts']=={'WAITING_IN_FLIGHT':1}
    client.status='SUCCEEDED';assert run(client,manifest(),path)['remaining']==0 and client.started==1


def test_failed_jobs_have_bounded_retries(tmp_path):
    client=Fake();client.status='FAILED';path=tmp_path/'checkpoint.json'
    assert run(client,manifest(),path,max_attempts=2)['counts']=={'FAILED':1}
    run(client,manifest(),path,max_attempts=2);assert client.started==2


def test_changed_sources_block_new_run(tmp_path):
    data=manifest();data['controls'][0]['sources'][0][1]='b'*64;client=Fake()
    assert run(client,data,tmp_path/'cp.json')['counts']=={'BLOCKED_SOURCE_CHANGED':1} and client.started==0


def test_checkpoint_bound_to_manifest(tmp_path):
    path=tmp_path/'cp.json';run(Fake(),manifest(),path);changed=manifest();changed['assessment_id']='other'
    with pytest.raises(ValueError,match='Manifest changed'):run(Fake(),changed,path)


@pytest.mark.parametrize('url',['https://public.example','http://127.0.0.1@public.example','http://127.0.0.1/api','file:///tmp'])
def test_remote_batch_target_rejected(url):
    with pytest.raises(ValueError):API(url,'unused','lab')


def test_unknown_report_can_legitimately_persist_no_citations():
    from scripts.run_control_batch import validate_persisted_citations
    class Connection:
        def execute(self,*args):return self
        def fetchone(self):return ([],)
    proof=dict(assessment_id='lab',results=[dict(evaluation_id=1,evidence_ids=[])])
    validate_persisted_citations(Connection(),proof)
    proof['results'][0]['evidence_ids']=['invented']
    with pytest.raises(ValueError,match='differ'):validate_persisted_citations(Connection(),proof)


def test_ambiguous_post_is_not_automatically_repeated(tmp_path):
    import requests
    class Ambiguous(Fake):
        def start(self,cid):self.started+=1;raise requests.ConnectionError('No response after POST')
    client=Ambiguous();path=tmp_path/'cp.json'
    assert run(client,manifest(),path)['counts']=={'AMBIGUOUS_START':1}
    run(client,manifest(),path);assert client.started==1


def test_modified_completed_report_rejects_resume(tmp_path):
    path=tmp_path/'cp.json';run(Fake(),manifest(),path);(tmp_path/'A.6.2-job1.json').write_text('{}')
    with pytest.raises(ValueError,match='Saved report changed'):run(Fake(),manifest(),path)
