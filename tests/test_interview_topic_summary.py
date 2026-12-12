import json
import base64
from hashlib import sha256

import pytest

from scripts.summarize_interview_topics import page, summarize
from pathlib import Path


def test_missing_quote_is_not_absent_and_false_quote_not_compared(tmp_path,monkeypatch):
    p=tmp_path/'trial.json'
    row=dict(id='neutral',scenario_id='phishing',question='Câu hỏi',answer='Tôi báo SOC.',
        expected=[False,False,True],actual=[False,False,True],variant='missing',
        feedback={'model_assessment':dict(event='ollama_chat_returned',status='HUMAN_REVIEW',
            raw={'evidence':[{'criterion':'safe_response','quote':'Không có trong câu gốc'},
                             {'criterion':'report','quote':'Tôi báo SOC.'}]})})
    fixture=tmp_path/'fixture.json';fixture.write_text(json.dumps({'cases':[row]})+'\n',encoding='utf-8',newline='\n')
    monkeypatch.setattr('scripts.summarize_interview_topics.FIXTURES',[fixture])
    digest=sha256(fixture.read_bytes()).hexdigest()
    p.write_text(json.dumps(dict(fixture_sha256=digest,rows=[row])),encoding='utf-8')
    data=summarize(p);group=data['groups']['phishing']
    assert group['not_cited']==1 and group['invalid_quotes']==1
    assert (group['qwen_cited_match'],group['qwen_cited_compared'])==(1,1)
    assert data['expert_labels']==0 and 'neutral' in page(data)
    assert sha256(base64.b64decode(data['source_base64'])).hexdigest()==data['source_sha256']
    fixture.write_bytes(fixture.read_bytes().replace(b'\n',b'\r\n'))
    assert summarize(p)['fixture_sha256']==digest
    historical_digest=sha256(fixture.read_bytes()).hexdigest()
    fixture.write_bytes(fixture.read_bytes().replace(b'\r\n',b'\n'))
    p.write_text(json.dumps(dict(fixture_sha256=historical_digest,rows=[row])),encoding='utf-8')
    assert summarize(p)['fixture_sha256']==historical_digest
    p.write_text(json.dumps(dict(fixture_sha256=digest,rows=[row,row])),encoding='utf-8')
    with pytest.raises(ValueError,match='Duplicate'):summarize(p)


@pytest.mark.parametrize('name,count',[('basic',30),('adversarial',21)])
def test_saved_synthetic_reports_recalculate_from_embedded_original(name,count,tmp_path):
    root=Path(__file__).resolve().parents[1]
    path=root/f'docs/defense/ac06-ten-topics-{name}-1212.json'
    data=json.loads(path.read_text(encoding='utf-8'))
    raw=base64.b64decode(data['source_base64'],validate=True)
    assert sha256(raw).hexdigest()==data['source_sha256']
    source=tmp_path/'original.json';source.write_bytes(raw)
    recalculated=summarize(source)
    assert recalculated['groups']==data['groups']
    assert data['completed_rows']==count and len(data['groups'])==10
    assert data['expert_labels']==0
    assert data['measurement']['api_mocked'] is False
    assert path.with_suffix('.html').read_text(encoding='utf-8')==page(data)
