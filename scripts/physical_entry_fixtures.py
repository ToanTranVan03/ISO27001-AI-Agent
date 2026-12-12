"""Versioned synthetic door records; no claim that a physical controller was changed."""
import argparse,csv,json
from datetime import datetime,timedelta,timezone
from hashlib import sha256
from pathlib import Path
from uuid import uuid4


def create(root,assessment_id,phase):
    root=Path(root);folder=root/phase
    if folder.exists():raise ValueError('Keep the original fixture; use a new directory')
    folder.mkdir(parents=True);now=datetime.now(timezone.utc)
    old=json.loads((root/'before'/'policy.json').read_text(encoding='utf-8')) if phase=='after' else None
    credential=old['trial_credentials'] if old else [uuid4().hex[:10],uuid4().hex[:10]]
    people=[dict(subject_id='TRIAL-PERSON-01',site_id='SITE-A',zone_id='SERVER-A')]
    permissions=[];events=[]
    for index,card in enumerate(credential):
        person='TRIAL-PERSON-0'+str(index+1);active=phase=='before' or index==0
        permissions.append(dict(credential_id=card,subject_id=person,site_id='SITE-A',zone_id='SERVER-A',status='active' if active else 'revoked',valid_from=(now-timedelta(days=1)).isoformat(),valid_until=(now+timedelta(days=1)).isoformat()))
        events.append(dict(event_id=uuid4().hex,credential_id=card,subject_id=person,site_id='SITE-A',zone_id='SERVER-A',entered_at=now.isoformat(),outcome='granted' if active else 'denied'))
    hashes={}
    for role,data in [('authorized_people',people),('permissions',permissions),('entry_events',events)]:
        path=folder/(role+'-'+phase+'.csv')
        with path.open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
        hashes[role+'_sha256']=sha256(path.read_bytes()).hexdigest()
    policy=dict(evidence_schema='physical-entry-policy-v1',assessment_id=assessment_id,site_id='SITE-A',zone_id='SERVER-A',version='entry-2' if old else 'entry-1',
        trial_credentials=credential,is_synthetic=True,effective_at=(now-timedelta(seconds=1)).isoformat(),measured_at=now.isoformat(),expires_at=(now+timedelta(days=1)).isoformat(),**hashes)
    if old:policy['supersedes_version']=old['version']
    (folder/'policy.json').write_text(json.dumps(policy,indent=2),encoding='utf-8');return policy


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',required=True);parser.add_argument('--assessment',required=True);parser.add_argument('--phase',choices=['before','after'],required=True);args=parser.parse_args();create(args.root,args.assessment,args.phase)
