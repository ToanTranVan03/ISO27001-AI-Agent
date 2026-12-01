"""Collect and assess the isolated A.8.13 lab cases through the live A.8 flow."""

import argparse
import json
from pathlib import Path

from agent_core import a8_assessment as a8
from evidence_collectors.a8_live import collect_live


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--container', default='iso-a8-lab')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output already exists')
    control = next(control for control in a8.catalog('live') if control['control_id'] == 'A.8.13')
    scenarios = {
        'conforming': 'Compliant',
        'mixed': 'Partially Compliant',
        'incomplete': 'Insufficient Evidence',
        'nonconforming': 'Non-Compliant',
    }
    rows = []
    for profile, expected in scenarios.items():
        evidence = collect_live(profile, control, container=args.container)
        result = a8.assess(control, evidence, 'rules')
        rows.append(dict(profile=profile, expected=expected, evidence=evidence, result=result))
        print(f"{profile}: {evidence['evidence_id']} {result['status']}")
    passed = all(row['result']['status'] == row['expected'] and row['evidence']['asset_id'] for row in rows)
    report = dict(scope='isolated-synthetic-backup-and-restore', control=control, assessor='rules',
                  implementation_sha256=a8.implementation_hash(), passed=passed, cases=rows)
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write('\n')
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
