"""Seal A.8 evidence, replay historical mismatches, and export blind candidate packs."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
from time import perf_counter

from agent_core import a8_assessment as a8
from agent_core.a8_benchmark import score
from run_a8_decision_check import checked, write


def seal(directory, name, value):
    value['sha256'] = a8.digest(value)
    write(directory/name, value)


def historical():
    path = a8.ROOT/'docs/a8-results/raw-v2-combined.json'
    report = json.loads(path.read_text(encoding='utf-8-sig'))
    labels = {item['case_id']: item for item in report['reference_snapshot']}
    rows = []
    for index, run in enumerate(report['reports'], 1):
        for record in run['records']:
            label = labels[record['case_id']]
            if record['status'] != label['expected']:
                rows.append(dict(case_id=f"{record['case_id']}@{index}", original_case=record['case_id'],
                    profile=run['profile'], evidence=record['evidence'], expected=label['expected'],
                    label_origin=label.get('label_origin','designer'), historical_status=record['status'],
                    historical_error=record['error'], historical_rationale=record['rationale'],
                    historical_execution_source=record['execution_source'], historical_report_sha256=run['sha256'],
                    historical_rubric=run['rubric_version'], control=dict(control_id=record['control_id'],
                        name=record['name'],checks=record['criteria_checks'],criteria=record['criteria_details'])))
    return rows


def candidate(directory):
    """Author fresh synthetic source files with distinct assets, not copied fixtures."""
    root = directory/'candidate-originals'
    control = next(c for c in a8.catalog() if c['control_id']=='A.8.8')
    spec = importlib.util.spec_from_file_location('_a88_candidate_capture',a8.ROOT/'evidence_collectors/a8_raw.py')
    collector = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(collector)
    collector.ROOT = root
    cases = []
    for index,scenario in enumerate(('valid','unpatched','missing','conflict'),1):
        code=f'ABC-C{index:02}'
        # The collector restricts directory names to registered profiles.
        profile=a8.PROFILES[index-1]
        folder=root/profile/'A.8.8'
        folder.mkdir(parents=True,exist_ok=False)
        write(folder/'capture.json',dict(asset_id=f'ABC-NODE-{240+index}', observed_at='2026-11-25T15:00:00+07:00',
            source_kind='authored-synthetic-candidate'))
        (folder/'scanner.log').write_text('last_scan=2026-11-23T10:00:00+07:00' if scenario!='unpatched' else
                                         'last_scan=2026-11-12T10:00:00+07:00',encoding='utf-8')
        if scenario!='missing':
            (folder/'vulnerabilities.csv').write_text('record_id,severity,state\n'+
                f'ABC-OBS-{index},critical,'+('open' if scenario=='unpatched' else 'fixed')+'\n',encoding='utf-8')
        if scenario=='conflict':
            (folder/'secondary-capture.sha256').write_text(a8.digest({'source':'another synthetic capture'}),encoding='utf-8')
        evidence=collector.collect_raw(profile,control)
        evidence.update(source=f'candidate-lab://{code}',source_kind='authored-synthetic-candidate')
        cases.append(dict(case_id=code,profile=scenario,evidence=evidence,control=control))
    return cases


def prepare(directory):
    directory.mkdir(parents=True,exist_ok=False)
    prior=historical()
    labels=[{k:r.pop(k) for k in ('expected','label_origin')} | {'case_id':r['case_id']} for r in prior]
    historical_pack=dict(cases=prior,kind='historical-replay')
    seal(directory,'historical-sources.json',historical_pack)
    seal(directory,'historical-key.json',dict(labels=labels,source_sha256=historical_pack['sha256']))
    rows=candidate(directory)
    seal(directory,'candidate-sources.json',dict(cases=rows,kind='synthetic-candidate-awaiting-independent-review'))
    blind=[]
    for row in rows:
        evidence={k:v for k,v in row['evidence'].items() if k!='facts'}
        blind.append(dict(case_id=row['case_id'],control_id=row['control']['control_id'],
            rubric=row['control']['criteria'],evidence=evidence,review=dict(conclusion=None,citations=[],rationale='',confidence=None)))
    seal(directory,'candidate-blind.json',dict(cases=blind,scope='A.8.8 raw v2, synthetic lab only',
        instructions='Đọc nguồn và tiêu chí. Ghi kết luận, viện dẫn, căn cứ và độ chắc chắn trước khi xem kết quả máy.'))


def evaluate(directory):
    for group in ('historical','candidate'):
        pack=checked(directory/f'{group}-sources.json')
        key=checked(directory/'historical-key.json') if group=='historical' else None
        if key and key.get('source_sha256')!=pack['sha256']:
            raise ValueError('Historical key does not match the sealed sources')
        labels=key['labels'] if key else []
        for mode in ('rules','llm'):
            records=[]
            for row in pack['cases']:
                start=perf_counter()
                record=dict(case_id=row['case_id'],control_id=row['control']['control_id'],evidence=row['evidence'])
                try:
                    record.update(a8.assess_with_repair(row['control'],row['evidence'],mode),error=None)
                except Exception as exc:
                    record.update(status=None,error=type(exc).__name__,attempts=getattr(exc,'attempts',[]),
                                  diagnostic=getattr(exc,'diagnostic',None))
                record['duration_ms']=round((perf_counter()-start)*1000,2)
                records.append(record)
            comparison=score([dict(mode=mode,records=records)],labels)
            overclaims=[]
            for record in records:
                if not any(v is None for v in record['evidence']['facts'].values()):
                    continue
                for attempt in record['attempts']:
                    proposed=(attempt.get('diagnostic') or {}).get('proposed_status') or attempt.get('status')
                    if proposed in ('Compliant','Partially Compliant'):
                        overclaims.append(dict(case_id=record['case_id'],attempt=attempt['attempt'],proposal=proposed))
            seal(directory,f'{group}-{mode}.json',dict(mode=mode,source_sha256=pack['sha256'],
                model=os.getenv('OLLAMA_MODEL','qwen2.5:7b') if mode=='llm' else None,
                records=records,comparison=comparison,overclaim_attempts=overclaims,
                independent_rated=0,awaiting_independent=len(records) if group=='candidate' else None))
            print(group,mode,len(records),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=('prepare','evaluate'))
    parser.add_argument('directory',type=Path)
    args=parser.parse_args()
    (prepare if args.command=='prepare' else evaluate)(args.directory)
