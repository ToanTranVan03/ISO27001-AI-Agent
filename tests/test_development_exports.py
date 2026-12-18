import pytest
from scripts.development_export_fixtures import generate
from tests.test_technical_sources import load
from scripts.training_source_fixtures import AID
from agent_core.technical_sources import evaluate


@pytest.mark.parametrize('cid',['A.8.25','A.8.32'])
@pytest.mark.parametrize('case,expected',[('complete','Compliant'),('bad','Partially Compliant'),('missing','Insufficient Evidence')])
def test_development_exports_use_existing_rubric(tmp_path,cid,case,expected):
    folder=tmp_path/'sources';generate(cid,AID,folder,case)
    result=evaluate(cid,load(folder,cid),AID)
    assert result['conclusion']==expected
    if case!='missing':
        fields=[f for s in result['subjects'] for c in s['criterion_results'] for f in c['source_fields']]
        assert any(f.get('json_pointer','').endswith('/git_history' if cid=='A.8.32' else '/github_actions') for f in fields)


@pytest.mark.parametrize('case',['cancelled','skipped','scope'])
def test_actions_unknown_and_wrong_revision_do_not_pass(tmp_path,case):
    folder=tmp_path/'sources';generate('A.8.25',AID,folder,case)
    assert evaluate('A.8.25',load(folder,'A.8.25'),AID)['conclusion']=='Insufficient Evidence'

