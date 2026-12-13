"""Independent fail-closed expectations over every supplied-record control profile."""
from copy import deepcopy

import pytest

from agent_core.control_matrix import evaluate, profiles
from scripts.check_control_record_matrix import CLOCK, packet


MUTATIONS = ('policy_target', 'expired', 'future_policy', 'wrong_control',
             'missing_clock', 'wrong_version', 'mixed_unread', 'duplicate_identity')


def altered(control_id, variant):
    value = deepcopy(packet(control_id))
    import json
    if variant == 'policy_target':
        value['policy_scope']['target_id'] = 'another-asset'
    elif variant == 'expired':
        value['valid_until'] = CLOCK.isoformat()
    elif variant == 'future_policy':
        value['policy_scope']['effective_at'] = '2027-01-01T00:00:00+00:00'
    elif variant == 'wrong_control':
        value['control_id'] = 'A.5.1'
    elif variant == 'missing_clock':
        value.pop('observed_at')
    elif variant == 'wrong_version':
        value['rules_version'] = 'not-the-locked-rubric'
    elif variant == 'duplicate_identity':
        value['record_rows'] = [dict(record_id='duplicate', field='x', value=[],
                                     target_id=value['target_id'], observed_at=value['observed_at'],
                                     origin_reference='Synthetic observation', recorded_by='trial',
                                     subject_id='employee', site_id='site', asset_id='asset',
                                     inspection_id='inspection', confirmed_by='trial')] * 2
    sources = [dict(evidence_id='invariant-source', content=json.dumps(value))]
    if variant == 'mixed_unread':
        sources.append(dict(evidence_id='unread-original', content='Uninterpreted conflicting original'))
    return sources


@pytest.mark.parametrize('control_id', profiles())
@pytest.mark.parametrize('variant', MUTATIONS)
def test_invalid_context_never_becomes_compliant(control_id, variant):
    result = evaluate(control_id, altered(control_id, variant), 'engineering-trial', now=CLOCK)
    assert result['conclusion'] == 'Insufficient Evidence'
    assert all(row['missing_evidence'] for row in result['criteria'])
    assert not result['professional_confirmation'] and not result['certification_claim']
