"""Bind portable defense pages to saved observations, predictions and source bytes."""
import base64
from datetime import datetime
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'docs/defense'


class Archive(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.active = False
        self.payload = ''
        self.links = []
        self.feed((FOLDER / name).read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'script':
            self.active = attributes.get('id') == 'archived-files'
        if tag == 'a' and 'href' in attributes:
            self.links.append(attributes['href'])

    def handle_endtag(self, tag):
        if tag == 'script':
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.payload += data

    def files(self):
        result = {}
        for name, item in json.loads(self.payload).items():
            raw = base64.b64decode(item['base64'], validate=True)
            assert hashlib.sha256(raw).hexdigest() == item['sha256']
            result[name] = raw
        return result


def test_a819_archive_preserves_locked_inputs_and_denominators():
    files = Archive('a819-catalog-archive.html').files()
    manifest = json.loads(files['manifest.json'])
    summary = json.loads(files['summary.json'])
    assert summary['manifest'] == manifest
    for name in ('inputs', 'rubrics', 'reference'):
        assert hashlib.sha256(files[name + '.json']).hexdigest() == manifest[name + '_sha256']
    references = {row['blind_id']: row['reference'] for row in json.loads(files['reference.json'])}
    assert len(summary['cases']) == 5
    totals = {'proposal': 0, 'old_verify': 0, 'final': 0}
    for case in summary['cases']:
        assert references[case['blind_id']] == case['reference']
        assert len(case['traces']) == 2
        for trace in case['traces']:
            expected = case['reference'][trace['criterion']]
            for field in totals:
                totals[field] += trace[field]['compliance_status'] == expected
    assert totals == {'proposal': 7, 'old_verify': 7, 'final': 10}


def test_react_archive_binds_both_runs_to_read_counts_and_resume_condition():
    files = Archive('a88-react-archive.html').files()
    expected = {
        'a88-default-confirmation-report.json': ('21fe76c8-6f1f-49eb-a88f-16222dcb47af', 3, False),
        'a88-after-verify-report.json': ('5ae5ab4e-45cc-46cb-9233-03421582b2f6', 1, True),
    }
    for name, (run, before, resumed) in expected.items():
        data = json.loads(files[name])
        report = data['report']
        assert data['job_id'] == report['job_id'] == run
        events = report['audit_trail']
        verify = events.index('VERIFY')
        assert sum(x.startswith('REACT OBSERVE ') for x in events[:verify]) == before
        resumes = [json.loads(x[13:]) for x in events if x.startswith('REACT RESUME ')]
        assert any(x['event'] == 'started' for x in resumes) is resumed
        reads = [json.loads(x[14:]) for x in events if x.startswith('REACT OBSERVE ')]
        assert data['reads'] == reads
        assert len(reads) == (2 if resumed else 3)
        assert all(x['status'] == 'new_sources' and x['evidence_ids'] for x in reads)
        assert report['conclusion'] == 'Insufficient Evidence'
        if resumed:
            assert reads[-1]['tool'] == 'live_package_versions'
            assert reads[-1]['evidence_ids'] == ['LIVE-A88-d5d9ba1ea8187a4b148b']


def test_comparison_does_not_invent_historical_runtime_sha_or_model_labels():
    files = Archive('a88-react-archive.html').files()
    provenance = json.loads(files['react-comparison-provenance.json'])
    default = json.loads(files['a88-default-confirmation-report.json'])
    guided = json.loads(files['a88-after-verify-report.json'])
    proof = json.loads(files['a88-default-ollama-verification.json'])
    assert provenance['default']['execution_sha'] == 'd907ca31e3817b68ddf55f46f1ea52c4bfe2b94b'
    assert proof['job_id'] == default['job_id']
    assert proof['ollama_http_200'] == 3 and proof['one_job_one_evaluation']
    assert provenance['guided']['execution_sha'] is None
    assert provenance['guided']['uncommitted_integration_diff'] is True
    assert provenance['guided']['config']['early_stop_guidance'] is True
    assert provenance['guided']['remaining_seconds_at_verify'] is None
    for name, kind in [('a88-default-confirmation-report.json', 'default'), ('a88-after-verify-report.json', 'guided')]:
        assert hashlib.sha256(files[name]).hexdigest() == provenance[kind]['source_sha256']
    for data in (default, guided):
        report = data['report']
        assert all(row['gate'] == 'rubric_direct' for row in report['criterion_report']['criteria'])
        assert all(row['conclusion'] == 'Insufficient Evidence' for row in report['criterion_report']['criteria'])
    assert json.loads(files['a88-historical-default-report-80e8b9f4.json'])['job_id'] == '80e8b9f4-290c-4dc7-b6e2-d4dd50bf4df9'


def test_a819_source_scope_and_expiry_use_saved_measurement_time():
    files = Archive('a819-catalog-archive.html').files()
    summary = json.loads(files['summary.json'])
    inputs = {case['blind_id']: case for case in json.loads(files['inputs.json'])}
    for case in summary['cases'][:2]:
        trace = case['traces'][0]
        assert trace['criterion'] == 'installed_software_approved'
        sources = {item['evidence_id']: json.loads(item['content'])
                   for item in inputs[case['blind_id']]['sources']}
        inventory = sources[case['blind_id'] + '-inventory']['inventory']
        catalog = sources[case['blind_id'] + '-catalog']['catalog']
        assert inventory['asset_id'] == catalog['asset_id']
        assert inventory['finished_at'] == trace['package_catalog_report']['finished_at']
        assert set(trace['proposal']['proposed_evidence_ids']) <= set(sources)
        measured = datetime.fromisoformat(inventory['finished_at'])
        expires = datetime.fromisoformat(catalog['expires_at'])
        assert (measured < expires) is (case['blind_id'] == 'T01')
        assert trace['proposal']['compliance_status'] == 'Compliant'
        assert trace['final']['compliance_status'] == (
            'Compliant' if measured < expires else 'Insufficient Evidence')


def test_c06_preserves_wrong_quote_meaning_and_uncited_state():
    raw = Archive('ac06-c06-archive.html').files()['ac06-c06-excerpt.json']
    case = json.loads(raw)
    assert case['source']['event'] == 'ollama_chat_returned'
    assert case['source']['answer_sha256'] == hashlib.sha256(case['answer'].encode()).hexdigest()
    assert case['source_run_id'] == 'c7f61866-4b4b-401f-8edc-e101fe389ad2'
    reviews = {item['criterion']: item for item in case['after']['criterion_reviews']}
    safe = reviews['safe_response']
    assert safe['quotes'][0] in case['answer'] and safe['literal_valid'] is True
    assert safe['raw_proposed_label'] == 'present' and safe['status'] == 'CONTRADICTED'
    assert reviews['report']['status'] == 'NOT_CITED'
    assert reviews['report']['raw_proposed_label'] is None
    assert case['after']['status'] == 'HUMAN_REVIEW'


def test_a813_downloads_are_data_bytes_not_receipt_document_hashes():
    files = Archive('a813-restore-archive.html').files()
    report = json.loads(files['a813-backup-restore-lab-1201.json'])
    assert report == json.loads((ROOT / 'docs/a8-results/a813-backup-restore-lab-1201.json')
                                .read_text(encoding='utf-8'))
    ids = set()
    for case in report['cases'][:2]:
        artifacts = {item['artifact']: item for item in case['evidence']['artifacts']}
        for item in artifacts.values():
            assert hashlib.sha256(item['content'].encode()).hexdigest() == item['sha256']
        backup = json.loads(artifacts['backup-receipt.json']['content'])
        restore = json.loads(artifacts['restore-receipt.json']['content'])
        ids.add(backup['backup_id'])
        assert backup['backup_id'] == restore['backup_id']
        assert backup['asset_id'] == restore['asset_id'] == case['evidence']['asset_id']
        assert restore['input_sha256'] == artifacts['backup.dat']['sha256']
        assert restore['restored_sha256'] == artifacts['restored.dat']['sha256']
        assert artifacts['backup-receipt.json']['sha256'] != backup['backup_sha256']
        assert (restore['input_sha256'] == restore['restored_sha256']) is (case['profile'] == 'conforming')
    assert len(ids) == 2


def test_defense_links_work_without_private_machine_files():
    for name in ('start.html', 'a88-react-archive.html', 'a819-catalog-archive.html', 'ac06-c06-archive.html',
                 'a813-restore-archive.html'):
        archive = Archive(name)
        for link in archive.links:
            target = urlsplit(link)
            assert target.scheme != 'file'
            if target.scheme or not target.path:
                continue
            destination = (FOLDER / unquote(target.path)).resolve()
            assert destination.is_relative_to(ROOT)
            assert destination.is_file(), (name, link)
            assert not destination.is_relative_to(ROOT / 'work')
