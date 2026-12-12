import json
import httpx
from scripts.record_model_trace import recorder


def test_transport_trace_has_response_and_control_without_storing_request_text(tmp_path):
    path=tmp_path/'events.jsonl'
    request=httpx.Request('POST','http://127.0.0.1:11434/api/chat',json={
        'model':'local-test-model','messages':[{'role':'user','content':json.dumps({'control':'A.7.2'})}]})
    response=httpx.Response(200,json={'model':'local-test-model','message':{'content':'raw output'}},request=request)
    recorder(path)(response)
    event=json.loads(path.read_text(encoding='utf-8'))
    assert event['status_code']==200 and event['control_id']=='A.7.2'
    assert event['response']['message']['content']=='raw output'
    assert len(event['request_sha256'])==64 and len(event['response_sha256'])==64
    assert 'messages' not in event
