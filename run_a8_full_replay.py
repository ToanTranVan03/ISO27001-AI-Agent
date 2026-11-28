"""Replay archived raw v2 observations and preserve every result in a JSONL ledger."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
from time import perf_counter

from agent_core import a8_assessment as a8
from agent_core.a8_benchmark import score
from run_a8_decision_check import write


def archived():
    raw=json.loads((a8.ROOT/'docs/a8-results/raw-v2-combined.json').read_text(encoding='utf-8-sig'))
    labels={r['case_id']:r for r in raw['reference_snapshot']}
    cases=[]
    for index,report in enumerate(raw['reports'],1):
        for row in report['records']:
            cases.append(dict(case_id=f"{row['case_id']}@{index}", original_case=row['case_id'],
                control=dict(control_id=row['control_id'],name=row['name'],
                    checks=row['criteria_checks'],criteria=row['criteria_details']),
                evidence=row['evidence'],rubric=report['rubric_version'],
                previous_status=row['status'],previous_error=row['error'],
                historical_report_sha256=report['sha256'],reference=labels[row['case_id']]['expected']))
    return cases


def replay(row):
    start=perf_counter()
    result=dict(case_id=row['case_id'],control_id=row['control']['control_id'],evidence=row['evidence'])
    try:
        result.update(a8.assess_with_repair(row['control'],row['evidence'],'llm'),error=None)
    except Exception as error:
        result.update(status=None,error=type(error).__name__,attempts=getattr(error,'attempts',[]),
                      diagnostic=getattr(error,'diagnostic',{'code':type(error).__name__}))
    result['duration_ms']=round((perf_counter()-start)*1000,2)
    return result


def report(directory, cases, observed):
    by_id={row['case_id']:row for row in observed}
    labels=[dict(case_id=row['case_id'],expected=row['reference'],label_origin='historical-designer') for row in cases]
    comparison=score([dict(mode='llm',records=observed)],labels)
    differences=[]
    for row in cases:
        current=by_id.get(row['case_id'])
        if current is None:continue
        before=row['previous_status']==row['reference'] and not row['previous_error']
        after=current['status']==row['reference'] and not current['error']
        differences.append(dict(case_id=row['case_id'],control_id=row['control']['control_id'],
            source=row['evidence']['evidence_id'],source_hash=row['evidence']['source_sha256'],
            reference=row['reference'],before=row['previous_status'],before_error=row['previous_error'],
            after=current['status'],after_error=current['error'],execution_source=current.get('execution_source'),
            difference=('fixed' if after else 'still_wrong') if not before else ('unchanged_correct' if after else 'new_mismatch')))
    summary=dict(total=len(cases),unique=len({row['original_case'] for row in cases}),
        executed=len(observed),remaining=len(cases)-len(observed),
        evidence_gate=sum(row.get('execution_source')=='evidence-availability-check' for row in observed),
        qwen_cases=sum(row.get('execution_source')!='evidence-availability-check' for row in observed),
        errors=sum(bool(row['error']) for row in observed),
        value_errors=sum(row['error']=='ValueError' for row in observed),
        correct=sum(row['correct'] is True for row in comparison['cases']),comparison=comparison,differences=differences)
    if differences:
        with (directory/'before-after.csv').open('w',encoding='utf-8-sig',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(differences[0]))
            writer.writeheader()
            writer.writerows(differences)
    (directory/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    args=parser.parse_args()
    directory=args.directory
    directory.mkdir(parents=True,exist_ok=True)
    cases=archived()
    model=os.getenv('OLLAMA_MODEL','qwen2.5:7b')
    models=a8.ollama.Client(host=os.getenv('OLLAMA_HOST','http://localhost:11434'),timeout=10).list().models
    selected=next(row for row in models if row.model==model)
    manifest=dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        implementation_sha256=a8.implementation_hash(),sources_sha256=a8.digest(cases),model=model,
        model_digest=selected.digest,model_options=dict(temperature=0,num_predict=400,num_ctx=4096),
        note='Exact archived evidence and rubric. Local current model digest. Historical digest unavailable.')
    if (directory/'manifest.json').exists():
        if json.loads((directory/'manifest.json').read_text(encoding='utf-8'))!=manifest:
            raise ValueError('Sources, code or model changed. Use another output directory.')
    else:
        write(directory/'manifest.json',manifest)
    ledger=directory/'runs.jsonl'
    observed=[json.loads(line) for line in ledger.read_text(encoding='utf-8').splitlines()] if ledger.exists() else []
    if any(result['case_id']!=row['case_id'] for result,row in zip(observed,cases)) or len(observed)>len(cases):
        raise ValueError('Ledger does not match the archived order')
    try:
        with ledger.open('a',encoding='utf-8') as stream:
            for case in cases[len(observed):]:
                result=replay(case)
                stream.write(json.dumps(result,ensure_ascii=False)+'\n')
                stream.flush()
                observed.append(result)
                if len(observed)%6==0:
                    report(directory,cases,observed)
                    print(f'{len(observed)}/{len(cases)}',flush=True)
    finally:
        report(directory,cases,observed)


if __name__=='__main__':
    main()
