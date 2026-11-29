"""Run the isolated A.8.8 ReAct experiment against local Ollama."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen
from uuid import UUID

import ollama
from dotenv import dotenv_values

from agent_core.a88_readonly_react import RUBRIC, TARGET, run
from lab_a8.software_update_demo import REQUIRED_VERSION, matches_baseline, run_linux_demo

FIXTURES = Path(__file__).resolve().parent / 'docs/a8-results/a88-react-fixtures-v2.json'


def collect_linux_baseline():
    receipt = run_linux_demo(lambda *_: None)
    if (receipt['status'] != 'AWAITING_APPROVAL' or receipt['execution'] is not None
            or receipt['approval'] is not None or receipt['after'] is not None):
        raise ValueError('Unexpected execution in read-only collection')
    source_hash = hashlib.sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest()
    return ('LIVE-A88-' + source_hash[:16],
            {**receipt['before'], 'environment_id': TARGET['environment_id']}, receipt)


def approved_measurement(draft):
    """Fetch an existing receipt from the authenticated lab API, using no update endpoint."""
    endpoint = 'http://127.0.0.1:8001'
    assessment, finding, action = (str(UUID(draft[key])) for key in
                                   ('assessment_id', 'finding_id', 'action_id'))
    credentials = dotenv_values(Path(__file__).resolve().parent / '.env')
    login = json.dumps(dict(username=credentials['INITIAL_ADMIN_USERNAME'],
                            password=credentials['INITIAL_ADMIN_PASSWORD'])).encode()
    with urlopen(Request(endpoint + '/api/auth/login', data=login,
                         headers={'Content-Type': 'application/json'}), timeout=5) as response:
        token = json.load(response)['access_token']
    with urlopen(Request(f'{endpoint}/api/assessments/{assessment}/remediation',
                         headers={'Authorization': 'Bearer ' + token}), timeout=5) as response:
        board = json.load(response)
    document = next(row['document'] for row in board['records']
                    if row['kind'] == 'finding' and row['record_id'] == finding)
    item = next(row for row in document['actions'] if row['action_id'] == action)
    approval = next((e for e in reversed(document['history'])
                     if e.get('action_id') == action and e.get('command') == 'approve'), None)
    receipt = item.get('software_lab_receipt') or {}
    binding = draft['target']
    if (not approval or document['control_id'] != 'A.8.8'
            or document.get('software_target') != binding or receipt.get('binding') != binding
            or binding['environment_id'] != f'{assessment}:linux_lab'
            or binding['application'] != TARGET['application']
            or receipt.get('workflow_approval') != {'actor': approval['actor'], 'at': approval['at']}
            or (receipt.get('execution') or {}).get('status') != 'SUCCEEDED'
            or not receipt.get('after')):
        raise ValueError('Missing approved Linux receipt or target mismatch')
    before, after = receipt['before'], receipt['after']
    if (not matches_baseline(binding, before, receipt['plan']['target'])
            or after['application'] != binding['application'] or after['platform'] != binding['system']):
        raise ValueError('Before and after observations do not match the approved target')
    source_hash = hashlib.sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest()
    return ('LIVE-A88-' + source_hash[:16],
            {**after, 'environment_id': binding['environment_id']}, receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--case', help='Run one case from the frozen fixture suite')
    mode.add_argument('--linux-baseline', action='store_true', help='Read a new baseline from the disposable Linux lab')
    mode.add_argument('--approved-after', type=Path, help='Read the persisted measurement of a specific approved lab action')
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Choose a new output to preserve history')
    sealed = FIXTURES.read_bytes()
    suite = json.loads(sealed)
    if suite['rubric'] != RUBRIC:
        parser.error('Fixture rubric version mismatch')
    cases = [case for case in suite['cases'] if args.case is None or args.case == case['id']]
    if args.linux_baseline:
        cases = [dict(id='linux-baseline', group='live', expected='KEEP_OPEN')]
    if args.approved_after:
        draft = json.loads(args.approved_after.read_text(encoding='utf-8'))
        try:
            measurement = approved_measurement(draft)
        except (KeyError, StopIteration, ValueError, OSError) as error:
            parser.error(f'Approved receipt unavailable ({type(error).__name__}): check approval, execution and target')
        version = measurement[1]['version']
        cases = [dict(id='linux-approved-after', group='live',
                      expected='REQUEST_REVIEW' if version == REQUIRED_VERSION else 'KEEP_OPEN')]
    if not cases:
        parser.error('Unknown case')
    host = 'http://127.0.0.1:11434'
    model = 'qwen2.5:7b'
    selected = next((item for item in ollama.Client(host=host, timeout=5).list().models
                     if item.model == model), None)
    if selected is None:
        parser.error(f'Model not installed in local Ollama: {model}')
    options = dict(temperature=0, num_predict=220, num_ctx=2048)
    calls = []

    def choose(facts, timeout):
        observation = facts['observation']
        if observation is None:
            instruction = 'Request the read_saved_measurement tool with evidence_ids=[] to get a measurement.'
        else:
            instruction = (
                'Công cụ đọc đã trả kết quả. Ánh xạ comparison sang action: '
                'MISSING -> COLLECT_EVIDENCE; PRESENT_VERSION_DIFFERS -> KEEP_OPEN; '
                'PRESENT_VERSION_MATCHES -> REQUEST_REVIEW; WRONG_TARGET, STALE_SOURCE hoặc CONFLICTING_SOURCE '
                '-> CHECK_CONFLICT. Phiên bản hiện diện dù khác phiên bản yêu cầu vẫn là phép đo. '
                f'Điền evidence_ids đúng {json.dumps([observation["source_id"]])}.'
            )
            facts = {'measurement_present': observation['available'],
                     'required_version': facts['required_version'],
                     'measured_version': (observation['measurement'] or {}).get('version'),
                     'source_id': observation['source_id'], 'rubric': facts['rubric'],
                     'comparison': facts['comparison'], 'target': facts['target'],
                     'observed_at': (observation['measurement'] or {}).get('observed_at'),
                     'observed_target': (observation['measurement'] or {}).get('environment_id')}
        system = ('Use only supplied data. ' + instruction + ' Trả JSON có đúng ba trường '
                  'action, evidence_ids và reason. Ghi reason ngắn gọn bằng tiếng Việt.')
        messages = [{'role': 'system', 'content': system},
                    {'role': 'user', 'content': json.dumps(facts)}]
        call = {'messages': messages, 'timeout_seconds': timeout}
        calls.append(call)
        response = ollama.Client(host=host, timeout=timeout).chat(
            model=model, format='json', options=options, messages=messages).message.content
        call['raw_response'] = response
        return response

    with args.output.open('x', encoding='utf-8') as stream:
        results = []
        for case in cases:
            calls.clear()
            fixture = {key: value for key, value in case.items() if key != 'expected'}
            result = run(case['id'], choose, fixture=fixture,
                         binding=draft['target'] if args.approved_after else None,
                         collect=(lambda: measurement) if args.approved_after else
                         collect_linux_baseline if args.linux_baseline else None)
            steps = result['steps']
            proposal = steps[1]['choice'] if len(steps) == 2 else None
            source_id = steps[0].get('tool_result', {}).get('source_id') if steps else None
            result.update(group=case['group'], expected=case['expected'], model_proposal=proposal,
                          calls=list(calls), proposal_correct=bool(
                              proposal and proposal['action'] == case['expected']
                              and proposal['evidence_ids'] == [source_id] and source_id))
            result.update(action_correct=bool(proposal and proposal['action'] == case['expected']),
                          citation_correct=bool(proposal and source_id and proposal['evidence_ids'] == [source_id]))
            results.append(result)
        json.dump(dict(model=model, model_digest=selected.digest, options=options,
                       fixture_sha256=None if args.linux_baseline or args.approved_after
                       else hashlib.sha256(sealed).hexdigest(), results=results),
                  stream, ensure_ascii=False, indent=2)
    for result in results:
        print(result['case'], result['decision'], result['display_explanation'])


if __name__ == '__main__':
    main()
