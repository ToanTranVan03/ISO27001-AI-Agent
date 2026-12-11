import pytest

from backend.training_semantic import annotate, review_proposal
from compliance_ai.semantic import SemanticResult
from compliance_ai.semantic_review import MeaningAudit, inspect_claims


def proposal(quote, review=False):
    return SemanticResult(review=review, evidence=[{'criterion':'safe_response','quote':quote}])


def audit(quote, relation):
    return MeaningAudit(judgements=[{'criterion':'safe_response','quote':quote,'relation':relation,
                                    'rationale':'Đối chiếu ý nghĩa với toàn câu trả lời.'}])


@pytest.mark.parametrize('answer,relation,status', [
    ('Tôi tránh mở tệp lạ và gọi bộ phận hỗ trợ.', 'supports', 'SUPPORTED_ADVISORY'),
    ('Tôi không kiêng thao tác trên liên kết lạ.', 'contradicts', 'CONTRADICTED'),
    ('Tôi đã nhập thông tin trước khi báo hỗ trợ.', 'contradicts', 'CONTRADICTED'),
    ('Tôi có lẽ sẽ kiểm tra qua một kênh khác.', 'uncertain', 'NEEDS_REVIEW'),
])
def test_meaning_uses_supplied_relation_not_a_literal_keyword_exception(answer,relation,status):
    result=inspect_claims(answer,proposal(answer),audit(answer,relation))
    row=result['criterion_reviews'][1]
    assert row['literal_valid'] is True and row['status']==status
    assert result['human_review_required'] is True
    assert result['status']==('ADVISORY' if relation=='supports' else 'HUMAN_REVIEW')
    assert all(x['raw_proposed_label'] is None for x in result['criterion_reviews'] if x['criterion']!='safe_response')


def test_omission_never_means_absence_and_raw_review_cannot_be_removed():
    result=inspect_claims('Tôi không mở tệp lạ.',proposal('Tôi không mở tệp lạ.',True),audit('Tôi không mở tệp lạ.','supports'))
    assert result['status']=='HUMAN_REVIEW'
    assert result['review_reasons']==['MODEL_REQUESTED_REVIEW']
    assert result['criterion_reviews'][2]['status']=='NOT_CITED'
    assert result['criterion_reviews'][2]['raw_proposed_label'] is None


@pytest.mark.parametrize('kind',['missing','extra','changed_quote','duplicate'])
def test_invalid_audit_fails_closed(kind):
    q='Tôi không nhấn vào đường dẫn.'
    a=audit(q,'supports')
    if kind=='missing':a.judgements=[]
    if kind=='extra':a.judgements.append(a.judgements[0].model_copy(update={'criterion':'report'}))
    if kind=='changed_quote':a.judgements[0].quote='Một đoạn khác trong câu trả lời.'
    if kind=='duplicate':a.judgements.append(a.judgements[0])
    result=inspect_claims(q,proposal(q),a)
    assert result['status']=='HUMAN_REVIEW' and result['meaning_audit_valid'] is False


def test_literal_match_without_meaning_audit_remains_review():
    q='Tôi tránh mở trang không rõ nguồn.'
    result=inspect_claims(q,proposal(q))
    assert result['criterion_reviews'][1]['status']=='UNVERIFIED_MEANING'
    assert result['status']=='HUMAN_REVIEW'


def test_actual_annotation_preserves_raw_claim_and_keyword_result(monkeypatch):
    monkeypatch.setenv('ISO_TRAINING_SEMANTIC_MODEL','qwen2.5:7b')
    monkeypatch.setenv('ISO_ISOLATED_TEST','1')
    q='Tôi không tránh truy cập trang lạ, rồi báo SOC.'
    original=proposal(q)
    calls=[]
    def model_call(model,prompt,data,schema):
        calls.append(data)
        return (original if schema is SemanticResult else audit(q,'contradicts')),{'model':model}
    monkeypatch.setattr('backend.training_semantic.local_json',model_call)
    f={'checks':{'safe_response':False}}
    annotate(f,q,'Nêu cách xử lý thông báo đáng ngờ.')
    m=f['model_assessment']
    assert m['raw']==original.model_dump() and m['status']=='HUMAN_REVIEW'
    assert m['meaning_audit']['event']=='ollama_meaning_audit_returned'
    assert m['criterion_reviews'][1]['status']=='CONTRADICTED'
    assert f['checks']=={'safe_response':False}
    assert len(calls)==2 and 'expected' not in calls[1]


def test_audit_failure_keeps_original_response(monkeypatch):
    def fail(*args): raise TimeoutError()
    monkeypatch.setattr('backend.training_semantic.local_json',fail)
    q='Tôi xác minh bằng số điện thoại nội bộ.'
    r=review_proposal('qwen2.5:7b',q,'Tình huống thử.',proposal(q))
    assert r['status']=='HUMAN_REVIEW'
    assert r['meaning_audit']['event']=='meaning_audit_unavailable_or_invalid'


def test_invalid_literal_never_requests_meaning_model(monkeypatch):
    def fail(*args): raise AssertionError('Should not call model')
    monkeypatch.setattr('backend.training_semantic.local_json',fail)
    r=review_proposal('qwen2.5:7b','Tôi chỉ nhận thấy người gửi lạ.','Tình huống thử.',proposal('Tôi tránh mở tệp lạ.'))
    assert r['criterion_reviews'][1]['status']=='INVALID_CITATION'
