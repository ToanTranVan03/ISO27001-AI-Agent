"""Prepare rule-contract smoke inputs, NOT a domain-complete 56-control benchmark."""
import argparse,json
from datetime import datetime,timedelta,timezone
from pathlib import Path
from agent_core.control_matrix import profiles,VERSION
from scripts.run_control_batch import save,digest


def prepare(aid,output):
    folder=Path(output);folder.mkdir(parents=True,exist_ok=True);now=datetime.now(timezone.utc)
    start=(now-timedelta(hours=1)).isoformat();end=(now+timedelta(days=1)).isoformat();files={}
    for cid,profile in profiles().items():
        facts={};policy={}
        for rule in profile['checks']:
            left=right=['LAB-RECORD-01']
            if rule['op'] in ('min','max'):left=right=5
            if rule['op']=='equal':left=right='a'*64 if 'sha256' in rule['left'] or 'sha256' in rule['right'] else 'lab-version-01'
            if rule['op'] in ('before','fresh'):left=start;right=end
            facts[rule['left']]=left;(policy if rule['policy'] else facts)[rule['right']]=right
        packet=dict(protocol='control-record-evidence-v1',rules_version=VERSION,assessment_id=aid,control_id=cid,
            target_id='synthetic-contract-test',origin_reference='Synthetic rule-contract smoke; no professional attestation',
            observed_at=start,valid_until=end,policy_version='research-contract-test-1',is_synthetic=True,
            policy_scope=dict(target_id='synthetic-contract-test',effective_at=start,expires_at=end),facts=facts,policy=policy)
        path=folder/(cid+'.json');save(path,packet);files[cid]=dict(file=path.name,sha256=digest(packet))
    save(folder/'locked-expected.json',dict(synthetic=True,classification='rule-contract smoke only',expected={cid:'Compliant' for cid in files},files=files))
    return files


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assessment',required=True);p.add_argument('--output',required=True);a=p.parse_args();prepare(a.assessment,a.output)
