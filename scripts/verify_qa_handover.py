"""Validate the public QA matrices without requiring private work/ artifacts."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(directory: Path) -> dict:
    summary = json.loads((directory / 'summary.json').read_text(encoding='utf-8'))

    def rows(name):
        with (directory / name).open(encoding='utf-8-sig', newline='') as handle:
            return list(csv.DictReader(handle))

    groups = rows('business-function-matrix.csv')
    assert len(groups) == len({r['id'] for r in groups}) == summary['business_groups']
    assert dict(Counter(r['status'] for r in groups)) == summary['business_statuses']
    controls = rows('56-control-matrix.csv')
    expected = {f'A.{group}.{i}' for group, size in ((6, 8), (7, 14), (8, 34))
                for i in range(1, size + 1)}
    assert len(controls) == summary['controls_ui'] == 56
    assert {r['control'] for r in controls} == expected
    fields = ('open_ui', 'upload_ui', 'run_ui', 'run_again_ui', 'json', 'original_hash', 'reload')
    for row in controls:
        assert all(row[field] == 'True' for field in fields), row['control']
        assert row['first_job'] and row['second_job'] != row['first_job'], row['control']
        assert len(row['source_sha256']) == 64, row['control']
        int(row['source_sha256'], 16)
    assert sum(int(r['catalog_criteria']) for r in controls) == summary['catalog_criteria']
    assert sum(int(r['structured_checks']) for r in controls) == summary['structured_checks']
    routes = rows('api-route-matrix.csv')
    assert len(routes) == summary['static_routes']
    ui = rows('ui-element-inventory.csv')
    assert dict(Counter(r['tag'] for r in ui)) == summary['ui_declarations']
    roles = rows('role-route-matrix.csv')
    assert sum(int(r['requests']) for r in roles) == summary['observed_requests']
    assert summary['checklist_pass'] == 11
    assert summary['expert_ac06'] == summary['expert_a88'] == 0
    return {'valid': True, 'business_groups': len(groups), 'controls': len(controls),
            'routes': len(routes), 'scope': 'Public matrix integrity, not a replay of UI or expert assessment'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=ROOT / 'docs/qa-pre-defense-final')
    args = parser.parse_args()
    print(json.dumps(verify(args.directory), ensure_ascii=False))


if __name__ == '__main__':
    main()
