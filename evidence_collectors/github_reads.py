"""Bounded official GitHub GETs for the explicitly authorized research repository."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
import re
import time
from pathlib import Path
import requests

REPOSITORY='ToanTranVan03/ISO27001-AI-Agent'
TOOLS=('read_github_commits','read_github_actions')
CONTROLS={'A.8.25','A.8.28','A.8.32'}
STORAGE_ROOT=Path(__file__).resolve().parents[1]/'work'/'github-reads'


def available(assessment,control):
    return (os.getenv('ISO_GITHUB_READS')=='1' and control in CONTROLS
            and str(assessment) in os.getenv('ISO_GITHUB_ASSESSMENTS','').split(',')
            and bool(re.fullmatch(r'[0-9a-f]{40}',os.getenv('ISO_GITHUB_COMMIT',''))))


def collect(tool,assessment,control,timeout):
    if tool not in TOOLS or not available(assessment,control) or timeout<=1:
        raise ValueError('GitHub ngoài đợt/control/SHA được server cho phép')
    deadline=time.monotonic()+min(timeout,20)
    revision=os.environ['ISO_GITHUB_COMMIT'];responses=[]
    root='https://api.github.com/repos/'+REPOSITORY
    def get(path):
        remaining=deadline-time.monotonic()
        if remaining<=0:raise TimeoutError('GitHub hết ngân sách thời gian')
        from evidence_collectors.github_http import get as cached_get
        response=cached_get(root+path,STORAGE_ROOT,assessment,deadline)
        if response.status_code in (403,429):raise ValueError('GITHUB_RATE_OR_ACCESS_LIMIT')
        if response.status_code!=200:raise ValueError('GITHUB_HTTP_'+str(response.status_code))
        if len(response.content)>1500000:raise ValueError('GITHUB_RESPONSE_TOO_LARGE')
        data=response.json()
        digest=sha256(response.content).hexdigest()
        directory=STORAGE_ROOT/sha256(str(assessment).encode()).hexdigest()[:20]
        directory.mkdir(parents=True,exist_ok=True)
        original=directory/(digest+'.json')
        if not original.exists():original.write_bytes(response.content)
        summary=data
        if path.startswith('/commits/') and '/pulls' not in path and isinstance(data,dict):
            summary=dict(sha=data.get('sha'),message=data.get('commit',{}).get('message','')[:500],
                changed_at=data.get('commit',{}).get('committer',{}).get('date'),
                files=[{k:f.get(k) for k in ('filename','status')} for f in data.get('files',[])[:30]],files_truncated=len(data.get('files',[]))>30)
        elif isinstance(data,list):
            summary=[({k:row.get(k) for k in ('sha','html_url')}|{'message':row.get('commit',{}).get('message','')[:300],
                'changed_at':row.get('commit',{}).get('committer',{}).get('date')}) if 'sha' in row else
                {k:v for k,v in row.items() if k in {'number','state','html_url','submitted_at','commit_id'}} for row in data[:10] if isinstance(row,dict)]
        elif isinstance(data,dict) and 'workflow_runs' in data:
            summary=[{k:r.get(k) for k in ('id','workflow_id','head_sha','status','conclusion','created_at','updated_at','html_url','path')} for r in data['workflow_runs'][:5]]
        elif isinstance(data,dict) and 'jobs' in data:
            summary=[{k:r.get(k) for k in ('id','name','status','conclusion','started_at','completed_at','html_url')} for r in data['jobs'][:10]]
        responses.append(dict(url=root+path,status=200,sha256=sha256(response.content).hexdigest(),
                              original_artifact=str(original.relative_to(STORAGE_ROOT)),artifact_root='work/github-reads',
                              cache_status=response.cache_status,retrieved_at=datetime.fromtimestamp(response.retrieved_at,timezone.utc).isoformat(),pagination_remaining=bool(response.headers.get('Link')),data=summary))
        return data
    if tool==TOOLS[0]:
        commit=get('/commits/'+revision)
        if not isinstance(commit,dict) or commit.get('sha')!=revision:raise ValueError('GITHUB_WRONG_REVISION')
        pulls=get('/commits/'+revision+'/pulls?per_page=10')
        if not isinstance(pulls,list):raise ValueError('GITHUB_INVALID_PULLS')
        if pulls:
            first=pulls[0];number=first.get('number')
            if type(number) is not int or first.get('base',{}).get('repo',{}).get('full_name')!=REPOSITORY:
                raise ValueError('GITHUB_WRONG_REPOSITORY')
            get('/pulls/'+str(number)+'/reviews?per_page=100')
        get('/commits?sha='+revision+'&per_page=5')
    else:
        runs=get('/actions/runs?head_sha='+revision+'&per_page=5')
        if not isinstance(runs,dict) or not isinstance(runs.get('workflow_runs'),list):raise ValueError('GITHUB_INVALID_RUNS')
        for run in runs['workflow_runs']:
            if run.get('head_sha')!=revision or run.get('repository',{}).get('full_name')!=REPOSITORY:
                raise ValueError('GITHUB_WRONG_REPOSITORY_OR_REVISION')
        if runs['workflow_runs']:
            rid=runs['workflow_runs'][0].get('id')
            if type(rid) is not int:raise ValueError('GITHUB_INVALID_RUN')
            get('/actions/runs/'+str(rid)+'/jobs?per_page=100')
    payload=dict(protocol='github-readonly-research-v1',repository=REPOSITORY,revision=revision,
        assessment_id=str(assessment),control_id=control,tool=tool,responses=responses,
        scope='Bounded snapshot: five commits, files of pinned commit, up to ten associated PRs; reviews of first PR; up to five workflow runs and jobs of first run. Not complete history, deployment approval, SAST report or ISO compliance.',
        observed_at=max(r['retrieved_at'] for r in responses),professional_confirmation=False)
    content=json.dumps(payload,ensure_ascii=False,sort_keys=True);digest=sha256(content.encode()).hexdigest()
    return dict(evidence_id='GITHUB-'+digest[:24],sha256_hash=digest,evidence_type='READONLY_GITHUB',
                source=root+'/commits/'+revision,content=content)
