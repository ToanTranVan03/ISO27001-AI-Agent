"""Freeze four known A.8.8 cases, then compare both engines on the same inputs."""
import argparse
import json
import os
from pathlib import Path
from time import perf_counter

from agent_core import a8_assessment as a8
from agent_core.a8_benchmark import score

PROFILES = ('conforming', 'nonconforming', 'incomplete', 'conflicting')
CONTROL = 'A.8.8'


def write(path, value):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)


def freeze(directory):
    control = next(c for c in a8.catalog('files') if c['control_id'] == CONTROL)
    sources = dict(kind='known-fixture-regression', control=control,
                   cases=[dict(case_id=f'{CONTROL}-{p}', profile=p, evidence=a8.collect(p, control))
                          for p in PROFILES])
    sources['sha256'] = a8.digest(sources)
    labels = json.loads((a8.LAB/'reference'/'designer_labels.json').read_text(encoding='utf-8'))
    expected = [r for r in labels if r['case_id'] in {c['case_id'] for c in sources['cases']}]
    if len(expected) != len(PROFILES):
        raise ValueError('Incomplete frozen designer key')
    write(directory/'sources.json', sources)
    key = dict(source_sha256=sources['sha256'], labels=expected)
    key['sha256'] = a8.digest(key)
    write(directory/'designer-key.json', key)


def checked(path):
    payload = json.loads(path.read_text(encoding='utf-8'))
    if payload['sha256'] != a8.digest({k: v for k, v in payload.items() if k != 'sha256'}):
        raise ValueError(f'Seal mismatch: {path.name}')
    return payload


def evaluate(directory):
    sources = checked(directory/'sources.json')
    key = checked(directory/'designer-key.json')
    if key['source_sha256'] != sources['sha256']:
        raise ValueError('Designer key belongs to another source pack')
    for mode in ('rules', 'llm'):
        records = []
        for case in sources['cases']:
            start = perf_counter()
            row = dict(control_id=CONTROL, case_id=case['case_id'], evidence=case['evidence'])
            try:
                row.update(a8.assess_with_repair(sources['control'], case['evidence'], mode))
                row['error'] = None
            except Exception as error:
                row.update(status=None, error=type(error).__name__, attempts=getattr(error,'attempts',[]),
                           diagnostic=getattr(error,'diagnostic',None))
            row['duration_ms'] = round((perf_counter()-start)*1000, 2)
            records.append(row)
        comparison = score([dict(records=records,mode=mode)],key['labels'])
        mismatches = [dict(case_id=r['case_id'], reference=c['expected'], prediction=r['status'],
                           source=r['evidence']['evidence_id'], source_sha256=r['evidence']['source_sha256'],
                           profile=case['profile'], attempts=r.get('attempts'), error=r['error'],
                           cause=r.get('diagnostic') or 'Cần đối chiếu căn cứ.')
                      for r,c,case in zip(records,comparison['cases'],sources['cases'])
                      if not c['correct'] or (c['first_pass_prediction'] != c['expected'])]
        unsafe = [dict(case_id=c['case_id'], profile=case['profile'],
                       first=c['first_pass_prediction']=='Compliant', final=c['prediction']=='Compliant')
                  for c,case in zip(comparison['cases'],sources['cases'])
                  if c['expected']!='Compliant' and 'Compliant' in (c['first_pass_prediction'],c['prediction'])]
        write(directory/f'{mode}-result.json',dict(source_sha256=sources['sha256'],label_sha256=key['sha256'],
            mode=mode,model=os.getenv('OLLAMA_MODEL','qwen2.5:7b') if mode=='llm' else None,
            generation_options=dict(temperature=0,num_predict=400,num_ctx=4096) if mode=='llm' else None,
            independent_expert_accuracy=None,records=records,comparison=comparison,
            mismatches=mismatches,false_compliant=unsafe))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('freeze', 'evaluate'))
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    if args.command=='freeze':
        args.directory.mkdir(parents=True,exist_ok=True)
        freeze(args.directory)
    else:
        evaluate(args.directory)


if __name__=='__main__':
    main()
