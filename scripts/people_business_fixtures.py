"""Synthetic regression inputs for the three independently reported HR failures."""
import argparse
import csv
import json
from hashlib import sha256
from pathlib import Path

from scripts.people_source_fixtures import create


def generate(control, assessment, output, case, seed=42):
    folder = Path(output)
    policy = create(control, assessment, folder, 'missing' if case == 'missing' and control == 'A.6.5'
                    else 'complete', seed, '2026-12-05T00:00:00+07:00')
    if case == 'complete' or case == 'missing' and control == 'A.6.5':
        return
    role = 'roster' if control == 'A.6.1' else 'returns'
    path = folder / (role + '.csv')
    with path.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    if control == 'A.6.1':
        rows[0]['employment_started_at'] = '2026-11-20T00:00:00+07:00' if case == 'bad' else ''
    else:
        rows.append(dict(rows[0], receipt_id='CONFLICT-SECOND', return_status='not_returned'))
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    policy['sources'][role] = sha256(path.read_bytes()).hexdigest()
    (folder / 'policy.json').write_text(json.dumps(policy, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--control', choices=['A.6.1', 'A.6.5'], required=True)
    parser.add_argument('--assessment', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--case', choices=['complete', 'bad', 'missing'], required=True)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    generate(args.control, args.assessment, args.output, args.case, args.seed)
