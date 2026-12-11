"""Portable synthetic CSV intake exercise; no expert data, database or model call."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import prepare_a88_criterion_handoff as a88  # noqa: E402
from backend.employee_workflow import training_feedback  # noqa: E402
from prepare_ac06_handoff import export_packet  # noqa: E402
from receive_ac06 import comparison, digest, receive  # noqa: E402

MODE = 'MOCK_TEST_ONLY'


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def write_csv(path, rows):
    with path.open('x', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def ac06_trial(folder, times):
    packet = folder / 'ac06-synthetic.zip'
    sha = export_packet(ROOT / 'frontend-react/tests/ac06-answers.json', packet,
                        packet_id='AC06-PORTABLE-TRIAL-v1')
    with ZipFile(packet) as archive:
        cases = json.loads(archive.read('cases.json'))
        rows = list(csv.DictReader(io.StringIO(archive.read('phieu-ac06.csv').decode('utf-8-sig'))))
    fixture = json.loads((ROOT / 'frontend-react/tests/ac06-answers.json').read_text(encoding='utf-8'))
    expected = {c['answer']: c['expected'] for c in fixture['cases'] + fixture['holdout']}
    system = {}
    for case in cases:
        checks = training_feedback(case['answer'])['checks']
        # Deliberate mock error and omission, not predictions from a model.
        quotes = ([{'criterion': 'recognize', 'quote': case['answer']},
                   {'criterion': 'safe_response', 'quote': case['answer']}]
                  if case['case_id'] == 'C06' else [])
        system[digest(case['answer'].encode())] = {
            'execution_mode': MODE, 'question_sha256': digest(case['question'].encode()),
            'checks': checks, 'model_assessment': {
                'status': 'HUMAN_REVIEW', 'run_id': MODE + '-C06', 'citations_valid': True,
                'raw': {'review': True, 'fixture': True, 'evidence': quotes},
                'criterion_reviews': [{'criterion': 'safe_response', 'status': 'CONTRADICTED',
                    'rationale': 'Mô phỏng: trích đúng chữ nhưng phủ định việc tránh nhấn.'}]
                if quotes else []}}
    for row in rows:
        case = next(c for c in cases if c['case_id'] == row['case_id'])
        index = list(training_feedback(case['answer'])['checks']).index(row['criterion'])
        row.update(reviewer='Codex — dữ liệu thử mô phỏng',
                   label='present' if expected[case['answer']][index] else 'absent',
                   citation=case['case_id'] + '.answer: ' + case['answer'],
                   rationale='DỮ LIỆU THỬ theo nhãn thiết kế; không phải nhận định chuyên gia.',
                   seen_system_result='no', **times)
    returned = folder / 'ac06-trial.csv'
    write_csv(returned, rows)
    write_json(folder / 'ac06-mock-system.json', system)
    before = digest(returned.read_bytes())
    first = receive(packet, returned, folder / 'ac06-ledger', sha, test_data=True)
    repeat = receive(packet, returned, folder / 'ac06-ledger', sha, test_data=True)
    result = comparison(packet, folder / 'ac06-mock-system.json',
                        folder / 'ac06-ledger/labels.json', folder / 'ac06-result.json',
                        sha, test_data=True)
    assert not first['issues'] and not first['missing_pairs']
    assert (first['inserted'], repeat['inserted'], result['valid_test_labels']) == (27, 0, 27)
    assert result['valid_expert_labels'] == 0 and result['expert_agreement'] is None
    assert before == digest(returned.read_bytes())
    # The existing renderer is shared with real intake; mark this fixture conspicuously.
    html = folder / 'ac06-result.html'
    html.write_text(html.read_text(encoding='utf-8').replace('<h1>',
        '<p><strong>MOCK_TEST_ONLY: dữ liệu mô phỏng, không gọi Qwen; '
        'không phải kết quả chấm Codex hoặc chuyên gia đã lưu.</strong></p><h1>', 1), encoding='utf-8')
    return {'test_labels': 27, 'expert_labels': 0, 'repeat_inserted': repeat['inserted'],
            'packet_sha256': sha}


def a88_trial(folder, times):
    asset = 'synthetic-container-intake-only'
    run_id = 'eb522f23-ac89-5b3f-bba3-36c9200176ec'
    sources = {
        'trial-scan.json': {'asset_id': asset, 'periodicity_confirmed': False,
                            'scope': 'Mô phỏng kiểm kê một thời điểm; cảnh báo mô phỏng.'},
        'trial-packages.json': {'asset_id': asset, 'output': 'sample-package 1.0.0',
                               'scope': 'Container mô phỏng; không có hồ sơ vá OS trên VM.'},
        'trial-os.json': {'asset_id': asset, 'output': 'Debian lab mô phỏng',
                         'scope': 'Container mô phỏng, không phải VM được cấp quyền.'}}
    raw = {name: json.dumps(value, ensure_ascii=False, indent=2).encode()
           for name, value in sources.items()}
    rubric = ('# Rubric nghiên cứu A.8.8 · dữ liệu thử\n\n' + '\n\n'.join(
        key + ': ' + value for key, value in a88.REQUIRED.items())).encode()
    manifest = {'schema': 'portable-intake-trial-v1', 'test_data': True,
                'run_id': run_id, 'asset_id': asset, 'rubric_version': a88.VERSION,
                'rubric_sha256': digest(rubric),
                'sources': {name: digest(value) for name, value in raw.items()}}
    manifest['packet_sha256'] = a88.digest(manifest)
    form = a88.blank_form(manifest)
    manifest['form_sha256'] = digest(form)
    packet = folder / 'a88-synthetic.zip'
    with ZipFile(packet, 'x', ZIP_DEFLATED) as archive:
        for name, value in raw.items():
            archive.writestr(name, value)
        archive.writestr(a88.RUBRIC, rubric)
        archive.writestr(a88.FORM, form)
        archive.writestr(a88.GUIDE, 'DỮ LIỆU THỬ. Không dùng gói này để chấm chuyên gia.')
        archive.writestr(a88.MANIFEST, json.dumps(manifest))
    rows = list(csv.DictReader(io.StringIO(form.decode('utf-8-sig'))))
    for row in rows:
        patch = row['criterion'] == a88.CRITERIA[1]
        row.update(reviewer='Codex — dữ liệu thử mô phỏng',
                   conclusion=a88.FAIL if patch else a88.MISSING,
                   citations='trial-packages.json:$.scope' if patch else 'trial-scan.json:$.periodicity_confirmed',
                   rationale='DỮ LIỆU THỬ: cố ý bất đồng ở vá OS để kiểm mẫu số; '
                             'nguồn container chưa chứng minh vá trên VM.',
                   seen_agent_result='no', **times)
    returned = folder / 'a88-trial.csv'
    write_csv(returned, rows)
    run = {'job_id': run_id, 'execution_mode': MODE, 'started_at': times['started_at'],
           'finished_at': times['submitted_at'], 'criterion_report': {'criteria': [
               {'criterion_id': key, 'conclusion': a88.MISSING,
                'evidence_ids': [name.removesuffix('.json') for name in sources],
                'rationale': 'Kết luận mô phỏng: thiếu chính sách/lịch sử quét và hồ sơ vá VM.'}
               for key in a88.CRITERIA]}}
    report = folder / 'a88-mock-report.json'
    write_json(report, run)
    result = {'execution_mode': MODE, 'packet_sha256': manifest['packet_sha256'],
              'zip_sha256': digest(packet.read_bytes()),
              **a88.checked_return(run, manifest, sources, returned, test_data=True)}
    assert not result['issues']
    assert (result['test_labels'], result['expert_labels'], result['comparison']['matched']) == (2, 0, 1)
    a88.write_comparison_output(folder / 'a88-result.json', packet, report, manifest, sources, result)
    html = folder / 'a88-result.html'
    html.write_text(html.read_text(encoding='utf-8').replace('<h1>',
        '<p><strong>MOCK_TEST_ONLY: bộ nguồn và kết luận giả lập, '
        'khác lượt A.8.8 chấm mù đã khóa.</strong></p><h1>', 1), encoding='utf-8')
    return {'test_labels': 2, 'expert_labels': 0, 'matched': 1, 'comparable': 2,
            'run_id': run_id}


def run(output):
    folder = Path(output).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    now = datetime.now(timezone(timedelta(hours=7)))
    times = {'started_at': (now - timedelta(minutes=4)).isoformat(),
             'submitted_at': (now - timedelta(minutes=1)).isoformat()}
    result = {'execution_mode': MODE, 'expert_labels': 0,
              'timestamps_are_fixture_values': True,
              'ac06': ac06_trial(folder, times), 'a88': a88_trial(folder, times)}
    result['files'] = {str(path.relative_to(folder)): digest(path.read_bytes())
                       for path in sorted(folder.rglob('*')) if path.is_file()}
    write_json(folder / 'manifest.json', result)
    (folder / 'index.html').write_text('<!doctype html><html lang="vi"><meta charset="utf-8">'
        '<title>Nhận phiếu · lab mô phỏng</title><h1>MOCK_TEST_ONLY · thử luồng nhận phiếu</h1>'
        '<p>Không có nhãn chuyên gia hoặc cuộc gọi Qwen. Không thay các gói chấm mù đã khóa.</p>'
        '<p><a href="ac06-result.html#C06-safe_response">AC06 · mở dòng C06</a></p>'
        '<p><a href="a88-result.html#os_patch_verification">A.8.8 · mở dòng bất đồng</a></p>',
        encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='work/intake-portable',
                        help='Thư mục mới; từ chối ghi đè kết quả hoặc phiếu đã có.')
    args = parser.parse_args()
    results = run(args.output)
    print(json.dumps({k: v for k, v in results.items() if k != 'files'}, ensure_ascii=False, indent=2))
