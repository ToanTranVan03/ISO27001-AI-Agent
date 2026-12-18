from concurrent.futures import ThreadPoolExecutor
import json
import time
from unittest.mock import Mock
import pytest
from evidence_collectors import github_http as h
from tests.test_github_reads import response


def test_cache_and_duplicate_calls_share_one_response(tmp_path,monkeypatch):
    get=Mock(return_value=response({'sha':'a'*40}));monkeypatch.setattr(h.requests,'get',get)
    def call():return h.get('https://api.github.com/test',tmp_path,'scope',time.monotonic()+5)
    with ThreadPoolExecutor(max_workers=2) as executor:rows=list(executor.map(lambda _:call(),range(2)))
    assert get.call_count==1 and rows[0].content==rows[1].content
    assert {r.cache_status for r in rows}=={'network','fresh_cache'}


@pytest.mark.parametrize('headers,kind',[({'Retry-After':'120'},'temporary_throttle'),({'X-RateLimit-Remaining':'0','X-RateLimit-Reset':'9999999999'},'primary_api_limit')])
def test_rate_limit_persists_and_prevents_duplicate_requests(tmp_path,monkeypatch,headers,kind):
    get=Mock(return_value=response({'message':'rate limit'},429,headers));monkeypatch.setattr(h.requests,'get',get)
    with pytest.raises(ValueError):h.get('https://api.github.com/test',tmp_path,'scope',time.monotonic()+5)
    with pytest.raises(ValueError,match='COOLDOWN'):h.get('https://api.github.com/other',tmp_path,'another-scope',time.monotonic()+5)
    pause=json.loads(next(tmp_path.rglob('pause.json')).read_text())
    assert pause['kind']==kind and pause['until']>=time.time()+60 and get.call_count==1


def test_access_denied_does_not_retry_or_claim_rate_limit(tmp_path,monkeypatch):
    get=Mock(return_value=response({'message':'Resource not accessible'},403));monkeypatch.setattr(h.requests,'get',get)
    with pytest.raises(ValueError,match='ACCESS_DENIED'):h.get('https://api.github.com/test',tmp_path,'scope',time.monotonic()+5)
    assert get.call_count==1


def test_connection_retry_is_bounded(tmp_path,monkeypatch):
    get=Mock(side_effect=h.requests.ConnectionError());monkeypatch.setattr(h.requests,'get',get)
    with pytest.raises(h.requests.ConnectionError):h.get('https://api.github.com/test',tmp_path,'scope',time.monotonic()+5)
    assert get.call_count==2


def test_expired_cache_revalidates_etag(tmp_path,monkeypatch):
    get=Mock(side_effect=[response({'ok':True},headers={'ETag':'test'}),response({},304)])
    monkeypatch.setattr(h.requests,'get',get)
    first=h.get('https://api.github.com/test',tmp_path,'scope',time.monotonic()+5)
    file=next(tmp_path.rglob('*.json'));entry=json.loads(file.read_text());entry['at']=0;file.write_text(json.dumps(entry))
    second=h.get('https://api.github.com/test',tmp_path,'scope',time.monotonic()+5)
    assert second.content==first.content and second.cache_status=='etag_revalidated'
    assert get.call_args.kwargs['headers']['If-None-Match']=='test'


def test_repeated_throttle_increases_wait(tmp_path,monkeypatch):
    monkeypatch.setattr(h.requests,'get',lambda *a,**kw:response({'message':'temporarily throttled'},429))
    for attempt in (1,2):
        with pytest.raises(ValueError):h.get('https://api.github.com/test',tmp_path,'scope',time.monotonic()+5)
        file=tmp_path/'pause.json';pause=json.loads(file.read_text())
        assert pause['attempts']==attempt and pause['until']>=time.time()+60*2**(attempt-1)-1
        pause['until']=0;file.write_text(json.dumps(pause))
