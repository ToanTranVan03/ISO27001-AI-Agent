"""Sequential source-bound lab jobs with durable resume. Never substitutes a mock model."""
import argparse
from datetime import datetime,timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import time
from urllib.parse import urlparse
import requests


def digest(value):
    return sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp');temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8');temporary.replace(path)


def source_key(control):
    return sorted((e['evidence_id'],e['sha256_hash']) for e in control['evidence'] if not e.get('is_sample'))


def validate_persisted_citations(con,proof):
    for item in proof['results']:
        saved=con.execute('SELECT evidence_ids FROM evaluations WHERE evaluation_id=%s AND assessment_id=%s',
            (item['evaluation_id'],item.get('assessment_id',proof['assessment_id']))).fetchone()
        if saved is None:raise ValueError('Record evaluation missing from PostgreSQL')
        if 'evidence_ids' in item:
            if saved[0]!=item['evidence_ids']:raise ValueError('Record report citations differ from PostgreSQL')
        elif not item.get('evidence_id') or item['evidence_id'] not in saved[0]:
            raise ValueError('Record report does not match PostgreSQL evidence_ids')


def run(client,manifest,checkpoint,*,max_attempts=2,timeout=180,clock=time.monotonic,sleep=time.sleep):
    """Keep an in-flight job on timeout, resume it rather than creating another job."""
    if max_attempts not in (1,2,3):raise ValueError('Retry limit must be 1–3')
    ids=[c['control_id'] for c in manifest['controls']]
    if len(set(ids))!=len(ids) or not ids:raise ValueError('Missing/duplicate controls')
    path=Path(checkpoint);identity=digest(manifest)
    state=json.loads(path.read_text(encoding='utf-8')) if path.exists() else dict(manifest_sha256=identity,results={},synthetic=True)
    if state['manifest_sha256']!=identity:raise ValueError('Manifest changed; use a separate checkpoint')
    for cid in ids:state['results'].setdefault(cid,dict(status='NOT_RUN',attempts=0,history=[]))
    save(path,state)
    for entry in manifest['controls']:
        cid=entry['control_id'];item=state['results'].setdefault(cid,dict(status='NOT_RUN',attempts=0,history=[]))
        if item['status']=='SUCCEEDED':
            artifact=path.parent/item['report']
            if sha256(artifact.read_bytes()).hexdigest()!=item['report_sha256']:raise ValueError('Saved report changed')
            continue
        if item['status']=='AMBIGUOUS_START':continue
        if source_key(client.control(cid))!=[tuple(x) for x in entry['sources']]:
            item.update(status='BLOCKED_SOURCE_CHANGED');save(path,state);continue
        while item['attempts']<max_attempts or item.get('job_id'):
            if not item.get('job_id'):
                item['attempts']+=1;item['status']='STARTING';save(path,state)
                try:item['job_id']=client.start(cid)['job_id']
                except requests.RequestException:
                    # The POST may have reached the server. Never issue a second POST blindly.
                    item['status']='AMBIGUOUS_START';save(path,state);break
                save(path,state)
            began=clock();item['status']='RUNNING';save(path,state)
            job=client.job(item['job_id'])
            while job['status'] not in ('SUCCEEDED','FAILED','INTERRUPTED') and clock()-began<timeout:
                sleep(1);job=client.job(item['job_id'])
            if job['status'] not in ('SUCCEEDED','FAILED','INTERRUPTED'):
                item['status']='WAITING_IN_FLIGHT';save(path,state);break
            if job['status']=='SUCCEEDED':
                report=client.report(item['job_id'])
                if report['control_id']!=cid or report['assessment_id']!=manifest['assessment_id']:raise ValueError('Report outside manifest')
                artifact=path.parent/(cid+'-'+item['job_id']+'.json');save(artifact,report)
                item.update(status='SUCCEEDED',report=artifact.name,report_sha256=sha256(artifact.read_bytes()).hexdigest(),
                    conclusion=report['conclusion'],started_at=report['started_at'],finished_at=report['finished_at'],
                    execution_mode=report.get('execution_mode'),react_steps=report.get('react_steps',[]))
                item.pop('job_id');save(path,state);break
            item['history'].append(job);item.pop('job_id');item['status']='FAILED';save(path,state)
    state['counts']={name:sum(r['status']==name for r in state['results'].values()) for name in {r['status'] for r in state['results'].values()}}
    state['remaining']=len(ids)-sum(r['status']=='SUCCEEDED' for r in state['results'].values())
    state['checked_at']=datetime.now(timezone.utc).isoformat();save(path,state);return state


class API:
    def __init__(self,url,token,aid):
        parsed=urlparse(url)
        if parsed.scheme!='http' or parsed.hostname not in ('127.0.0.1','localhost') or parsed.username or parsed.password or parsed.path not in ('','/'):
            raise ValueError('Only a loopback lab API is allowed')
        self.url=url.rstrip('/');self.aid=aid;self.session=requests.Session();self.session.trust_env=False;self.session.headers['Authorization']='Bearer '+token
    def call(self,method,path):
        response=self.session.request(method,self.url+path,timeout=30,allow_redirects=False)
        if 300<=response.status_code<400:raise ValueError('Redirected lab API rejected')
        response.raise_for_status();return response.json()
    def control(self,cid):return next(c for c in self.call('GET',f'/api/assessments/{self.aid}/enterprise/scope56')['controls'] if c['control_id']==cid)
    def start(self,cid):return self.call('POST',f'/api/assessments/{self.aid}/controls/{cid}/run?evidence_only=true')
    def job(self,jid):return self.call('GET','/api/jobs/'+jid)
    def report(self,jid):return self.call('GET','/api/jobs/'+jid+'/report')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--max-attempts',type=int,default=2)
    args=p.parse_args();manifest=json.loads(args.manifest.read_text(encoding='utf-8'))
    if manifest.get('synthetic') is not True:raise ValueError('Explicit synthetic lab manifest required')
    client=API(manifest['base_url'],os.environ['ISO_BATCH_TOKEN'],manifest['assessment_id'])
    result=run(client,manifest,args.checkpoint,max_attempts=args.max_attempts);print(json.dumps({'counts':result['counts'],'remaining':result['remaining']}))


if __name__=='__main__':main()
