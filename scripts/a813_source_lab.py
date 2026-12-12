"""Fixed backup/restore writes in a newly created, network-isolated disposable container."""
import argparse
from datetime import datetime,timezone
from hashlib import sha256
import json,os,re,subprocess
from pathlib import Path
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[1]
IMAGE='iso-a8-live-lab:v2'


def docker(*args):return subprocess.check_output(['docker',*args],timeout=45)
def now():return datetime.now(timezone.utc).isoformat()
def save(path,document):path.write_text(json.dumps(document,indent=2),encoding='utf-8')


def begin(folder,assessment_id):
    folder=Path(folder).resolve()
    if os.getenv('ISO_ISOLATED_TEST')!='1' or not folder.is_relative_to(ROOT/'work') or folder.exists():raise ValueError('New disposable work/ directory and isolated-test flag required')
    folder.mkdir(parents=True);name='iso-a813-source-'+uuid4().hex[:12]
    identity=docker('create','--name',name,'--network','none','--read-only','--tmpfs','/trial:rw,size=8m',IMAGE,'sleep','3600').decode().strip()
    state=dict(name=name,container_id=identity,asset_id=identity[:12],backup_id=str(uuid4()),assessment_id=assessment_id,started_at=now(),is_synthetic=True)
    save(folder/'state.json',state)
    try:
        docker('start',name)
        docker('exec',name,'sh','-c','printf "ABC synthetic backup record 20261212\\n" > /trial/source; cp /trial/source /trial/backup; printf "ABC deliberately different restore\\n" > /trial/restored')
        raw=docker('exec',name,'cat','/trial/backup');restored=docker('exec',name,'cat','/trial/restored')
        before=folder/'before';before.mkdir();(before/'backup.txt').write_bytes(raw);(before/'restored-before.txt').write_bytes(restored)
        backup=dict(schema='a813-backup-receipt-v1',backup_id=state['backup_id'],asset_id=state['asset_id'],object_id='/trial/source',
            data_file='backup.txt',created_at=now(),backup_sha256=sha256(raw).hexdigest(),assessment_id=assessment_id,is_synthetic=True)
        save(before/'backup-receipt.json',backup);state['backup']=backup;save(folder/'state.json',state)
        save(before/'restore-before.json',dict(schema='a813-restore-receipt-v1',backup_id=state['backup_id'],asset_id=state['asset_id'],object_id='/trial/source',
            restore_id=str(uuid4()),data_file='restored-before.txt',restored_at=now(),input_sha256=sha256(raw).hexdigest(),restored_sha256=sha256(restored).hexdigest(),is_synthetic=True))
    except Exception:
        docker('rm','-f',name);raise
    return state


def state_at(folder):
    folder=Path(folder).resolve()
    if os.getenv('ISO_ISOLATED_TEST')!='1' or not folder.is_relative_to(ROOT/'work'):raise ValueError('Isolated work/ state required')
    state=json.loads((folder/'state.json').read_text(encoding='utf-8'))
    if not re.fullmatch('iso-a813-source-[0-9a-f]{12}',state['name']):raise ValueError('Unexpected container name')
    actual=json.loads(docker('inspect',state['name']))[0]
    if actual['Id']!=state['container_id'] or actual['HostConfig']['NetworkMode']!='none' or not actual['HostConfig']['ReadonlyRootfs']:raise ValueError('Container identity/isolation changed')
    return folder,state


def repair(folder):
    folder,state=state_at(folder);after=folder/'after'
    if after.exists():raise ValueError('Repair already recorded; do not execute twice')
    docker('exec',state['name'],'cp','/trial/backup','/trial/restored')
    raw=docker('exec',state['name'],'cat','/trial/restored');after.mkdir();(after/'restored-after.txt').write_bytes(raw)
    save(after/'restore-after.json',dict(schema='a813-restore-receipt-v1',backup_id=state['backup_id'],asset_id=state['asset_id'],object_id='/trial/source',
        restore_id=str(uuid4()),data_file='restored-after.txt',restored_at=now(),input_sha256=state['backup']['backup_sha256'],restored_sha256=sha256(raw).hexdigest(),is_synthetic=True))
    return dict(asset_id=state['asset_id'],matched=sha256(raw).hexdigest()==state['backup']['backup_sha256'])


def finish(folder):
    folder,state=state_at(folder);docker('rm','-f',state['name']);save(folder/'cleanup.json',dict(container_id=state['container_id'],removed=True,at=now()))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('operation',choices=['begin','repair','finish']);p.add_argument('--folder',required=True);p.add_argument('--assessment');a=p.parse_args()
    if a.operation=='begin':print(json.dumps(begin(a.folder,a.assessment)))
    elif a.operation=='repair':print(json.dumps(repair(a.folder)))
    else:finish(a.folder)
