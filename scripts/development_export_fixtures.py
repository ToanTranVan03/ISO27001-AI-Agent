"""Reproducible synthetic exports for browser acceptance, never benchmark answers."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from scripts.technical_source_fixtures import create


def generate(cid,aid,output,case='complete',seed=42):
    create(cid,aid,output,'complete',seed)
    folder=Path(output);path=folder/'configuration-export.json'
    doc=json.loads(path.read_text(encoding='utf8'))
    for row in doc['records']:
        if cid=='A.8.28':
            row.pop('sast')
            run=dict(tool={'driver':{'name':'SYNTHETIC-SAST'}},invocations=[{'executionSuccessful':True}],results=[])
            row['sarif']={'version':'2.1.0','runs':[run]}
            if case=='bad':run['results']=[{'ruleId':'TRIAL-HIGH','properties':{'security-severity':'8.5'}}]
            if case=='missing':run.pop('results')
            if case=='unfinished':run['invocations'][0]['executionSuccessful']=False
            if case=='malformed':run['tool']=[]
            if case=='scope':row['system_id']='OTHER-SYSTEM'
            if case=='conflict':row['sast']={'status':'completed','issues':[]}
        elif cid=='A.8.32':
            change=row.pop('change')
            revision=change['applied_revision']
            row['git_history']=dict(repository='SYNTHETIC-REPO',deployed_revision=revision,applied_at=change['applied_at'],
                commits=[dict(sha=revision,committed_at=change['approved_at'],message='Synthetic application change',files=['app.json'])],
                approval=dict(revision=change['approved_revision'],approved_at=change['approved_at'],decision='approved',actor='TRIAL-APPROVER',reference=change['approval_reference']))
            if case=='bad':row['git_history']['approval']['revision']='b'*40
            if case=='missing':row['git_history'].pop('approval')
        elif cid=='A.8.25':
            pipeline=row.pop('pipeline')
            row['github_actions']=dict(workflow_id=123,id=456,html_url='https://example.invalid/synthetic-actions/456',head_sha='a'*40,expected_revision='a'*40,
                status='completed',conclusion='success',created_at='2026-12-10T00:00:00+07:00',updated_at='2026-12-10T01:00:00+07:00',
                test_scope=['synthetic-security-check'],security_scan_enabled=pipeline['security_scan_enabled'])
            if case=='bad':row['github_actions']['conclusion']='failure'
            if case=='missing':row['github_actions'].pop('test_scope')
            if case in {'cancelled','skipped'}:row['github_actions']['conclusion']=case
            if case=='scope':row['github_actions']['head_sha']='b'*40
    path.write_text(json.dumps(doc,ensure_ascii=False),encoding='utf8')
    pp=folder/'policy.json';policy=json.loads(pp.read_text(encoding='utf8'))
    policy['sources']['configuration_export']=sha256(path.read_bytes()).hexdigest()
    pp.write_text(json.dumps(policy,ensure_ascii=False),encoding='utf8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--control',required=True);p.add_argument('--assessment',required=True);p.add_argument('--output',required=True);p.add_argument('--case',default='complete');p.add_argument('--seed',type=int,default=42);a=p.parse_args()
    generate(a.control,a.assessment,a.output,a.case,a.seed)
