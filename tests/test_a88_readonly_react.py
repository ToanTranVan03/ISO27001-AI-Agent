import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from agent_core.a88_readonly_react import TARGET, run

SEALED_CASES = json.loads(
    Path('docs/a8-results/a88-react-fixtures-v2.json').read_text(encoding='utf-8'))['cases']


@pytest.mark.parametrize(('case', 'decision'), [
    ('missing', 'COLLECT_EVIDENCE'), ('unchanged', 'KEEP_OPEN'), ('updated', 'REQUEST_REVIEW'),
])
def test_next_step_uses_tool_result(case, decision):
    def choose(request, timeout):
        assert 0 < timeout <= 12
        if request['observation'] is None:
            return json.dumps(dict(action='read_saved_measurement', reason='read', evidence_ids=[]))
        obs = request['observation']
        version = (obs['measurement'] or {}).get('version')
        action = {None: 'COLLECT_EVIDENCE', '1.0.0': 'KEEP_OPEN', '1.1.0': 'REQUEST_REVIEW'}[version]
        return json.dumps(dict(action=action, reason='observed version', evidence_ids=[obs['source_id']]))

    trace = run(case, choose)
    assert trace['decision'] == decision
    assert trace['steps'][0]['tool_result'] == trace['steps'][1]['input']['observation']


@pytest.mark.parametrize('reply', [
    dict(action='run_shell', reason='write', evidence_ids=[]),
    dict(action='REQUEST_REVIEW', reason='skip read', evidence_ids=[]),
    dict(action='read_saved_measurement', reason='wrong target', evidence_ids=[], target='other'),
])
def test_denied_choice_never_reads_or_writes(reply):
    trace = run('updated', lambda *_: json.dumps(reply))
    assert trace['decision'] == 'MANUAL_REVIEW'
    assert all('tool_result' not in step for step in trace['steps'])


def test_false_conclusion_after_read_is_blocked():
    def choose(request, _):
        obs = request['observation']
        action, refs = ('REQUEST_REVIEW', [obs['source_id']]) if obs else ('read_saved_measurement', [])
        return json.dumps(dict(action=action, evidence_ids=refs, reason='test'))

    trace = run('unchanged', choose)
    assert trace['decision'] == 'MANUAL_REVIEW'
    assert trace['rejection'] == 'decision_or_citation_denied'


@pytest.mark.parametrize('case', SEALED_CASES, ids=lambda case: case['id'])
def test_versioned_observation_and_guard_agree_with_frozen_expectation(case):
    def choose(request, _):
        obs = request['observation']
        if obs is None:
            return json.dumps(dict(action='read_saved_measurement', reason='read', evidence_ids=[]))
        assert obs['available'] == (case['version'] is not None)
        if obs['available']:
            assert obs['measurement']['version'] == case['version']
        action = {'MISSING': 'COLLECT_EVIDENCE', 'PRESENT_VERSION_DIFFERS': 'KEEP_OPEN',
                  'PRESENT_VERSION_MATCHES': 'REQUEST_REVIEW', 'WRONG_TARGET': 'CHECK_CONFLICT',
                  'CONFLICTING_SOURCE': 'CHECK_CONFLICT'}[request['comparison']]
        return json.dumps(dict(action=action, reason='observed version', evidence_ids=[obs['source_id']]))

    trace = run(case['id'], choose, fixture={k: v for k, v in case.items() if k != 'expected'})
    assert trace['decision'] == case['expected']
    assert 'yêu cầu đúng phiên bản 1.1.0' in trace['display_explanation']
    assert f'FIXTURE-A88-{case["id"]}' in trace['display_explanation']
    assert 'observed version' not in trace['display_explanation']


@pytest.mark.parametrize(('stale', 'wrong_target', 'comparison'), [
    (True, False, 'STALE_SOURCE'), (False, True, 'WRONG_TARGET'),
])
def test_live_adapter_routes_invalid_measurement_to_review(stale, wrong_target, comparison):
    def collect():
        timestamp = datetime.now(timezone.utc) - timedelta(minutes=6 if stale else 0)
        return 'LIVE-TEST', dict(version='1.1.0', platform='Linux', health='ok',
                                application=TARGET['application'], sha256='1' * 64,
                                environment_id='other' if wrong_target else TARGET['environment_id'],
                                observed_at=timestamp.isoformat()), {'execution': None}

    def choose(request, _):
        if request['observation'] is None:
            return json.dumps(dict(action='read_saved_measurement', reason='read', evidence_ids=[]))
        assert request['comparison'] == comparison
        return json.dumps(dict(action='REQUEST_REVIEW', reason='incorrect', evidence_ids=['LIVE-TEST']))

    trace = run('live-test', choose, collect=collect)
    assert trace['decision'] == 'MANUAL_REVIEW'
    assert trace['rubric_expected'] == 'CHECK_CONFLICT'
    assert 'Chuyển rà thủ công' in trace['display_explanation']
    expected_reason = 'hết hạn' if stale else 'khác đích'
    assert expected_reason in trace['display_explanation']
