"""Compare an approved local Ollama model on the four sealed candidate cases."""
import argparse
import json
import os
from pathlib import Path

from run_a8_decision_check import checked
from run_a8_full_replay import a8, replay


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sealed_directory', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--model', required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output already exists')
    pack = checked(args.sealed_directory / 'candidate-sources.json')
    reports = [checked(args.sealed_directory / f'candidate-{mode}.json')
               for mode in ('rules', 'llm')]
    cases = pack['cases']
    ids = {row['case_id'] for row in cases}
    if len(cases) != 4 or len(ids) != 4 or any(
        report['source_sha256'] != pack['sha256']
        or len(report['records']) != 4
        or {row['case_id'] for row in report['records']} != ids
        for report in reports
    ):
        parser.error('Candidate reports do not match the sealed sources')
    baseline = [{row['case_id']: row for row in report['records']} for report in reports]
    if any(table[case['case_id']]['evidence']['source_sha256'] != case['evidence']['source_sha256']
           for table in baseline for case in cases):
        parser.error('Evidence hash mismatch in candidate reports')
    os.environ['OLLAMA_HOST'] = 'http://127.0.0.1:11434'
    os.environ['OLLAMA_MODEL'] = args.model
    models = a8.ollama.Client(host=os.environ['OLLAMA_HOST'], timeout=10).list().models
    model = next((entry for entry in models if entry.model == args.model), None)
    if model is None:
        parser.error('Approved model must already be installed in local Ollama')
    rows = []
    for case in cases:
        candidate = replay(case)
        comparison = dict(zip(('rules', 'qwen_pipeline'), (
            table[case['case_id']]['status'] for table in baseline), strict=True))
        rows.append(dict(result=candidate, **comparison))
    result = dict(model=args.model, model_digest=model.digest, source_sha256=pack['sha256'],
                  implementation_sha256=a8.implementation_hash(),
                  options=dict(temperature=0, num_predict=400, num_ctx=4096),
                  engine_errors=sum(bool(row['result']['error']) for row in rows),
                  model_cases=sum(row['result'].get('execution_source') != 'evidence-availability-check'
                                  for row in rows),
                  independent_agreement=None, cases=rows)
    result['agreement'] = {
        key: dict(total=len(rows), matching=sum(
            not row['result']['error'] and row[key] is not None and
            row['result']['status'] == row[key] for row in rows))
        for key in ('rules', 'qwen_pipeline')
    }
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
