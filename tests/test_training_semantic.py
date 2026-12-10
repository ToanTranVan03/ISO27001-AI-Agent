from backend.training_semantic import annotate
from compliance_ai.semantic import SemanticResult

def test_no_model_without_isolation(monkeypatch):
    monkeypatch.setenv('ISO_TRAINING_SEMANTIC_MODEL','qwen2.5:7b');monkeypatch.delenv('ISO_ISOLATED_TEST',raising=False)
    f={};annotate(f,'synthetic');assert f=={}

def test_citations_and_human_authority(monkeypatch):
    monkeypatch.setenv('ISO_TRAINING_SEMANTIC_MODEL','qwen2.5:7b');monkeypatch.setenv('ISO_ISOLATED_TEST','1')
    monkeypatch.setattr('backend.training_semantic.local_json',lambda *a:(SemanticResult(review=False,evidence=[{'criterion':'recognize','quote':'fabricated'}]),{}))
    f={'checks':{'recognize':False}};annotate(f,'an unrelated answer')
    assert f['model_assessment']['status']=='HUMAN_REVIEW'
    assert f['model_assessment']['citations_valid'] is False
    assert f['checks']=={'recognize':False}

def test_provider_error_keeps_human_review(monkeypatch):
    monkeypatch.setenv('ISO_TRAINING_SEMANTIC_MODEL','qwen2.5:7b');monkeypatch.setenv('ISO_ISOLATED_TEST','1')
    def fail(*a):raise TimeoutError()
    monkeypatch.setattr('backend.training_semantic.local_json',fail)
    f={};annotate(f,'synthetic answer');assert f['model_assessment']['status']=='HUMAN_REVIEW'
