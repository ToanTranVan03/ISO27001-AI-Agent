import csv
import json
from datetime import datetime
from hashlib import sha256

import pytest
from docx import Document
from openpyxl import Workbook

from agent_core.people_sources import evaluate
from agent_core.screening_time import screening_before_start
from evidence_collectors.source_intake import prepare, controls
from scripts.people_source_fixtures import create

AID = '4da8f01f-d5e9-4ef7-8adf-e37bc0b80c36'
AT = datetime.fromisoformat('2026-12-12T00:00:00+07:00')


def packet(tmp_path, extension, started):
    original = tmp_path / 'original'
    create('A.6.1', AID, original)
    target = tmp_path / 'converted'
    target.mkdir()
    policy = json.loads((original / 'policy.json').read_text(encoding='utf-8'))
    for role in ('roster', 'screenings', 'hr_reviews'):
        with (original / (role + '.csv')).open(encoding='utf-8', newline='') as stream:
            rows = list(csv.DictReader(stream))
        if role == 'roster' and started is not None:
            for row in rows:
                row['employment_started_at'] = started
        path = target / (role + extension)
        columns = list(rows[0])
        if extension == '.csv':
            with path.open('w', encoding='utf-8', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=columns)
                writer.writeheader()
                writer.writerows(rows)
        elif extension == '.json':
            path.write_text(json.dumps({'records': rows}, ensure_ascii=False), encoding='utf-8')
        elif extension == '.xlsx':
            book = Workbook()
            sheet = book.active
            sheet.append(columns)
            for row in rows:
                sheet.append([row[k] for k in columns])
            book.save(path)
            book.close()
        else:
            doc = Document()
            table = doc.add_table(rows=1, cols=len(columns))
            for cell, column in zip(table.rows[0].cells, columns):
                cell.text = column
            for row in rows:
                for cell, column in zip(table.add_row().cells, columns):
                    cell.text = str(row[column])
            doc.save(path)
        policy['sources'][role] = sha256(path.read_bytes()).hexdigest()
    (target / 'policy.json').write_text(json.dumps(policy), encoding='utf-8')
    kind = next(c for c in controls() if c['control_id'] == 'A.6.1')['expected_evidence_types'][0]
    sources = []
    for path in target.iterdir():
        parsed = prepare(AID, 'A.6.1', path.name, path.read_bytes(), kind, 'SYNTHETIC CHRONOLOGY TEST')
        sources.append({'evidence_id': parsed['evidence_id'], 'content': parsed['extracted_text']})
    return evaluate('A.6.1', sources, AID)


@pytest.mark.parametrize('extension', ['.csv', '.xlsx', '.json', '.docx'])
@pytest.mark.parametrize('started,expected', [
    ('2026-12-05T00:00:00+07:00', 'Compliant'),
    ('2026-11-20T00:00:00+07:00', 'Partially Compliant'),
    (None, 'Insufficient Evidence'), ('', 'Insufficient Evidence'),
    ('2026-12-05', 'Insufficient Evidence'),
    ('2026/12/05T00:00:00+07:00', 'Compliant'),
    ('2026-11-30T17:00:00Z', 'Compliant'),
])
def test_same_hr_chronology_across_supported_formats(tmp_path, extension, started, expected):
    result = packet(tmp_path, extension, started)
    assert result['conclusion'] == expected
    assert all(s['evidence'] and s['reasons'] for s in result['subjects'])
    if started:
        assert any('employment_started_at' in e.get('locations', {})
                   for e in result['subjects'][0]['evidence'])


def test_explicit_exception_is_linked_and_not_a_boolean_override():
    exception = dict(reference='HR-EX-1', approved_by='TEST-HR', status='approved',
                     approved_at='2026-11-10T00:00:00+07:00',
                     effective_at='2026-11-10T00:00:00+07:00',
                     expires_at='2027-01-01T00:00:00+07:00', deadline='2026-12-02T00:00:00+07:00',
                     employee_id='NV-TEST', screening_reference='SCREEN-TEST')
    args = ('2026-12-01T00:00:00+07:00', '2026-11-20T00:00:00+07:00', AT)
    assert screening_before_start(*args, exception=exception, employee_id='NV-TEST', screening_reference='SCREEN-TEST')
    for change in [{'approved_by': ''}, {'employee_id': 'OTHER'}, {'status': 'pending'},
                   {'expires_at': AT.isoformat()}, {'approved_at': '2026-12-01T00:00:00+07:00'}]:
        with pytest.raises(ValueError):
            screening_before_start(*args, exception=exception | change, employee_id='NV-TEST', screening_reference='SCREEN-TEST')
    assert not screening_before_start(*args)


def test_future_screening_is_missing_valid_evidence_not_a_known_violation():
    with pytest.raises(ValueError):
        screening_before_start('2027-01-01T00:00:00+07:00', '2027-01-02T00:00:00+07:00', AT)
