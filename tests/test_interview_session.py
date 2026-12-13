from copy import deepcopy

import pytest

from backend.employee_workflow import apply_event
from backend.interview_scenarios import scenarios


def start(rubric):
    return dict(kind='training', user_id='employee', guided_training=True,
                scenario_rubric=rubric, content=rubric['question'], state='WAITING_EMPLOYEE')


def respond(doc, answer, **extra):
    return apply_event(doc, 'answer_followup' if doc.get('responses') else 'respond',
                       dict(answer=answer, **extra), 'employee', 'operator',
                       '2026-12-13T10:00:00+07:00')


@pytest.mark.parametrize('rubric', scenarios(), ids=lambda s: s['id'])
def test_all_ten_topics_accumulate_only_same_session_and_keep_quotes(rubric):
    terms = [c['keywords'][0] for c in rubric['criteria'].values()]
    doc = respond(start(rubric), terms[0])
    first = deepcopy(doc['responses'][0])
    for term in terms[1:]:
        doc = respond(doc, term)
    row = doc['responses'][-1]
    assert all(row['feedback']['checks'].values())
    assert not row['feedback']['followup']
    assert row['feedback']['human_review_required'] and doc['state'] == 'AWAITING_REVIEW'
    assert doc['responses'][0] == first
    for refs in row['feedback']['session_evidence'].values():
        for ref in refs:
            original = next(t for t in doc['responses'] if t['response_id'] == ref['response_id'])
            assert original['answer'][ref['start']:ref['end']] == ref['quote']
    # Retest evidence is a new session, never inherited from the initial interview.
    doc.update(state='RETEST_READY', training={'completed_at': 'now', 'retest_prompt': rubric['retest']})
    retest = apply_event(doc, 'respond', {'answer': terms[0]}, 'employee', 'operator', 'now')
    assert sum(retest['responses'][-1]['feedback']['checks'].values()) == 1
    assert retest['responses'][-1]['session_id'] != row['session_id']


def test_conflict_not_silently_or_and_correction_is_explicit_append_only():
    rubric = scenarios()[0]
    doc = respond(start(rubric), 'Tôi báo IT qua kênh nội bộ.')
    doc = respond(doc, 'Tôi không báo IT.')
    assert 'report' in doc['responses'][-1]['feedback']['conflicts']
    assert not doc['responses'][-1]['feedback']['checks']['report']
    before = deepcopy(doc['responses'])
    doc = respond(doc, 'Tôi đính chính: tôi báo IT.', corrects_response_id='turn-2')
    assert doc['responses'][:2] == before
    assert doc['responses'][-1]['feedback']['checks']['report']
    with pytest.raises(ValueError):
        respond(doc, 'Tôi báo IT.', corrects_response_id='turn-2')


def test_wrong_correction_and_negation_and_decomposed_quotes():
    doc = respond(start(scenarios()[0]), 'Tôi không báo IT.')
    assert not doc['responses'][-1]['feedback']['checks']['report']
    with pytest.raises(ValueError):
        respond(doc, 'Tôi báo IT.', corrects_response_id='turn-99')
    doc = respond(doc, 'Tôi nghi giả mạo.')
    refs = doc['responses'][-1]['feedback']['session_evidence']['recognize']
    assert refs and refs[0]['quote'] in doc['responses'][-1]['answer']
