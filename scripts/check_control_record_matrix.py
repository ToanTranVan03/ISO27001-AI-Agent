"""Reproducible engineering acceptance of supplied-record rules, not an ISO audit."""
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import argparse
import csv
import html
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from agent_core.control_matrix import VERSION,evaluate,profiles  # noqa: E402

CLOCK=datetime(2026,12,12,tzinfo=timezone.utc)


def write(path,value):
    raw=(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    path.write_bytes(raw)
    return sha256(raw).hexdigest()


def packet(cid):
    """Deliberately synthetic, dimensioned inputs; expected outputs are locked separately."""
    p=dict(protocol='control-record-evidence-v1',rules_version=VERSION,assessment_id='engineering-trial',
        control_id=cid,target_id='synthetic-scope-01',observed_at='2026-12-11T12:00:00+00:00',
        valid_until='2026-12-13T12:00:00+00:00',policy_version='synthetic-policy-v1',is_synthetic=True,
        policy_scope=dict(target_id='synthetic-scope-01',effective_at='2026-12-01T00:00:00+00:00',expires_at='2027-01-01T00:00:00+00:00'),
        origin_reference='Generated engineering fixture; no external operational attestation',facts={},policy={})
    for r in profiles()[cid]['checks']:
        left=right=['synthetic-record-01']
        if r['op'] in ('max','min'):left=right=5
        if r['op']=='equal':left=right='a'*64 if 'sha256' in r['left'] or 'sha256' in r['right'] else 'synthetic-version-01'
        if r['op'] in ('before','fresh'):left='2026-12-10T00:00:00+00:00';right='2026-12-13T00:00:00+00:00'
        p['facts'][r['left']]=left
        (p['policy'] if r['policy'] else p['facts'])[r['right']]=right
    return p


def violate(p,r):
    left=r['left'];op=r['op']
    if op in ('subset','same_set'):p['facts'][left]=['unauthorized-'+left]
    elif op=='max':p['facts'][left]=999
    elif op=='min':p['facts'][left]=0
    elif op=='equal':p['facts'][left]='b'*64 if 'sha256' in left or 'sha256' in r['right'] else 'different-version'
    elif left=='screened_at':
        # A late screening is a known violation only when both events have happened.
        p['facts'][left]='2026-12-11T00:00:00+00:00'
        p['facts'][r['right']]='2026-12-10T00:00:00+00:00'
    else:p['facts'][left]='2026-12-14T00:00:00+00:00'


def cases(cid):
    good=packet(cid);bad=deepcopy(good)
    for r in profiles()[cid]['checks']:violate(bad,r)
    partial=deepcopy(good);r=profiles()[cid]['checks'][0]
    if r['op'] in ('subset','same_set'):partial['facts'][r['right']]=[]
    else:violate(partial,r)
    missing=deepcopy(good);missing['facts'].pop(r['left'])
    wrong=deepcopy(good);wrong['assessment_id']='other-campaign'
    def sources(*items):return [dict(evidence_id=f'synthetic-{i}',content=json.dumps(p)) for i,p in enumerate(items)]
    return [
        ('met',sources(good),None,'Compliant'),
        ('not_met',sources(bad),None,'Non-Compliant'),
        ('partial',sources(partial),None,'Partially Compliant'),
        ('missing',sources(missing),None,'Insufficient Evidence'),
        ('conflicting',sources(good,bad),None,'Insufficient Evidence'),
        ('wrong_scope',sources(wrong),None,'Insufficient Evidence'),
        ('excluded',sources(good),dict(applicable=False,recorded_by='synthetic-authorized-owner',reason='Synthetic test of trusted scope-decision channel'),'Not Applicable'),
    ]


def run(output):
    output.mkdir(parents=True,exist_ok=False)
    fixtures=output/'fixtures';fixtures.mkdir()
    manifest=dict(protocol='synthetic-control-record-acceptance-v1',clock=CLOCK.isoformat(),
        rule_registry_sha256=sha256((ROOT/'configs/control_record_rules.json').read_bytes()).hexdigest(),
        author='Codex',independent_expert_labels=False,scope='Engineering checks of declared record fields only',cases=[])
    jobs=[]
    for cid in profiles():
        for name,sources,decision,expected in cases(cid):
            path=fixtures/f'{cid}-{name}.json'
            digest=write(path,dict(control_id=cid,sources=sources,decision=decision))
            manifest['cases'].append(dict(control_id=cid,case=name,input=str(path.relative_to(output)),sha256=digest,expected=expected))
            jobs.append((cid,name,sources,decision,expected))
    # Freeze fixtures and expected engineering outcomes before executing the evaluator.
    lock_hash=write(output/'locked-manifest.json',manifest)
    results=[]
    for cid,name,sources,decision,expected in jobs:
        actual=evaluate(cid,sources,'engineering-trial',now=CLOCK,decision=decision)
        report_path=f'{cid}-{name}-report.json';write(output/report_path,actual)
        results.append(dict(control_id=cid,case=name,expected=expected,actual=actual['conclusion'],
            passed=actual['conclusion']==expected,report=report_path,scope=actual['scope']))
    totals=dict(controls=len(profiles()),cases=len(results),passed=sum(r['passed'] for r in results))
    summary=dict(protocol=manifest['protocol'],rules_version=VERSION,manifest_sha256=lock_hash,
        synthetic=True,classification='deterministic research rules; not model/expert accuracy',totals=totals,results=results)
    write(output/'results.json',summary)
    with (output/'matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['control_id','case','expected','actual','passed','report','scope'])
        writer.writeheader();writer.writerows(results)
    rows=''.join('<tr>'+''.join('<td>'+html.escape(str(r[k]))+'</td>' for k in ('control_id','case','expected','actual','passed'))+
                 '<td><a href="'+r['report']+'">Kết quả</a></td></tr>' for r in results)
    (output/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>Nghiệm thu luật hồ sơ 56 control</title>'+
        '<style>body{font:16px sans-serif;margin:30px}td,th{padding:8px;border:1px solid #aaa}table{border-collapse:collapse}</style>'+
        '<h1>Nghiệm thu luật hồ sơ 56 control</h1><p>Dữ liệu tổng hợp · Codex · không phải nhãn chuyên gia hoặc kiểm tra toàn bộ ISO.</p>'+
        '<p>'+html.escape(str(totals))+'</p><a href="locked-manifest.json">Manifest khóa trước chạy</a> · <a href="matrix.csv">CSV</a>'+
        '<table><tr><th>Control</th><th>Ca</th><th>Mong đợi</th><th>Thực tế</th><th>Khớp</th><th>Nguồn</th></tr>'+rows+'</table>',encoding='utf-8')
    return summary


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();result=run(args.output)
    print(json.dumps(result['totals']));raise SystemExit(0 if all(r['passed'] for r in result['results']) else 1)
