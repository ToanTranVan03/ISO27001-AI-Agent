from copy import deepcopy

import pytest

from backend.employee_workflow import apply_event
from backend.interview_scenarios import feedback, scenario, scenarios
from backend.training_semantic import annotate
from compliance_ai.semantic import SemanticResult


def test_bank_covers_exact_required_topics():
    bank=scenarios()
    assert len(bank)==10 and len({s['id'] for s in bank})==10
    assert {s['id'] for s in bank}=={'phishing','suspicious_usb','remote_work','lost_laptop',
        'reporting_incident','password_mfa','unauthorized_sharing','sensitive_docs','secure_screen','offboarding'}
    for s in bank:
        assert s['source_type']=='research_rubric' and s['question']!=s['retest']
        assert len(s['lesson'])>=30 and s['paraphrases'] and s['counterexamples']
        assert set(s['criteria'])=={'recognize','safe_response','report'}


@pytest.mark.parametrize('s',scenarios(),ids=lambda s:s['id'])
def test_each_topic_uses_snapshot_and_targeted_followups(s):
    original=deepcopy(s)
    row=feedback('Tôi chưa biết xử lý như thế nào.',s)
    assert len(row['followup'])==3 and row['human_review_required']
    assert row['rubric']==s['version']
    assert row['followup']==[c['followup'] for c in s['criteria'].values()]
    assert s==original
    doc=dict(kind='training',guided_training=True,scenario_rubric=s,user_id='employee',
             content=s['question'],state='WAITING_EMPLOYEE',responses=[],history=[])
    result=apply_event(doc,'respond',dict(answer='Tôi chưa biết cách xử lý.',note='Mô phỏng'),
                       'employee','operator','2026-12-12T00:00:00+07:00')
    assert result['responses'][0]['feedback']['rubric']==s['version']
    assert result['state']=='AWAITING_REVIEW'


def test_ollama_receives_topic_rubric_not_oracle(monkeypatch):
    monkeypatch.setenv('ISO_ISOLATED_TEST','1')
    monkeypatch.setenv('ISO_TRAINING_SEMANTIC_MODEL','qwen2.5:7b')
    calls=[]
    def reply(model,prompt,payload,schema):
        calls.append((prompt,payload))
        return SemanticResult(review=True,evidence=[]),{'http_status':200}
    monkeypatch.setattr('backend.training_semantic.local_json',reply)
    s=scenario('suspicious_usb');row={}
    annotate(row,'Tôi chưa biết xử lý USB.',s['question'],s)
    assert calls[0][1]['criteria']['safe_response']==s['criteria']['safe_response']['description']
    assert 'expected' not in calls[0][1]
    assert row['model_assessment']['status']=='HUMAN_REVIEW'


def test_unknown_topic_and_legacy_behavior():
    assert scenario('unknown') is None
    from backend.employee_workflow import training_feedback
    assert training_feedback('Giả mạo, không bấm và báo cáo SOC')['checks']['safe_response']


@pytest.mark.parametrize('text,expected',[
    ('Tôi báo IT qua kênh nội bộ.',True),
    ('Tôi không báo IT.',False),
    ('Tôi chưa từng báo SOC.',False),
    ('Tôi không hề báo SOC.',False),
    ('Tôi không báo IT, nhưng sau đó tôi báo SOC qua kênh nội bộ.',True),
])
def test_keyword_negation_is_not_a_positive_report(text,expected):
    assert feedback(text,scenario('secure_screen'))['checks']['report'] is expected


@pytest.mark.parametrize('s',scenarios(),ids=lambda s:s['id'])
def test_followup_is_owner_only_bounded_and_preserves_first_answer(s):
    doc=dict(kind='training',guided_training=True,scenario_rubric=s,user_id='employee',
             content=s['question'],state='WAITING_EMPLOYEE',responses=[],history=[])
    def reply(d,command='answer_followup',actor='employee'):
        return apply_event(d,command,dict(answer='Tôi chưa biết bước xử lý tiếp theo.',note='Mô phỏng'),
                           actor,'operator','2026-12-12T00:00:00+07:00')
    doc=reply(doc,'respond');first=deepcopy(doc['responses'][0])
    with pytest.raises(PermissionError):reply(doc,actor='another')
    for n in range(3):
        expected_question=doc['responses'][-1]['feedback']['followup'][0]
        doc=reply(doc)
        assert doc['responses'][-1]['prompt']==expected_question
        assert doc['followup_count']==n+1 and doc['responses'][0]==first
    with pytest.raises(ValueError):reply(doc)
