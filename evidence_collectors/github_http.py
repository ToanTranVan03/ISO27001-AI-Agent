"""Scoped cache and bounded, rate-aware GitHub GETs. No credentials in storage."""
import base64
from datetime import datetime,timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
import json
import math
from pathlib import Path
import threading
import time
from dataclasses import dataclass
import requests

_locks={}
_guard=threading.Lock()
HEADERS=('Link','ETag','Retry-After','X-RateLimit-Limit','X-RateLimit-Remaining','X-RateLimit-Reset','X-RateLimit-Resource')


@dataclass
class Reply:
    content: bytes
    headers: dict
    retrieved_at: float
    cache_status: str
    status_code: int=200

    def json(self):return json.loads(self.content)


def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data),encoding='utf8');temporary.replace(path)


def load(path):
    try:return json.loads(path.read_text(encoding='utf8'))
    except (OSError,ValueError):return {}


def get(url,root,scope,deadline):
    directory=Path(root)/'http-cache'/sha256(str(scope).encode()).hexdigest()[:20]
    with _guard:lock=_locks.setdefault(str(root),threading.Lock())
    if not lock.acquire(timeout=max(0,deadline-time.monotonic())):raise TimeoutError('GitHub cache lock deadline')
    try:
        cache=directory/(sha256(url.encode()).hexdigest()+'.json');pause=Path(root)/'pause.json'
        now=time.time();entry=load(cache)
        if entry and now-entry.get('at',0)<300:
            try:
                body=base64.b64decode(entry['body'],validate=True)
                if sha256(body).hexdigest()==entry['sha256']:
                    return Reply(body,entry['headers'],entry['at'],'fresh_cache')
            except (ValueError,KeyError):pass
        blocked=load(pause) or load(directory/'pause.json')
        if blocked.get('until',0)>now:raise ValueError('GITHUB_COOLDOWN_UNTIL_'+str(int(blocked['until'])))
        for attempt in range(2):
            remaining=deadline-time.monotonic()
            if remaining<=0:raise TimeoutError('GitHub HTTP deadline')
            headers={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
            if entry.get('headers',{}).get('ETag'):headers['If-None-Match']=entry['headers']['ETag']
            try:
                response=requests.get(url,headers=headers,timeout=min(remaining,6),allow_redirects=False)
            except (requests.Timeout,requests.ConnectionError):
                if attempt==0 and deadline-time.monotonic()>1:continue
                raise
            safe={k:response.headers[k] for k in HEADERS if k in response.headers}
            if response.status_code in (403,429):
                try:message=str(response.json().get('message',''))[:200]
                except (ValueError,AttributeError):message=''
                primary=safe.get('X-RateLimit-Remaining')=='0'
                limited=response.status_code==429 or primary or 'rate limit' in message.lower() or 'throttl' in message.lower()
                if not limited:raise ValueError('GITHUB_ACCESS_DENIED')
                attempts=min(int(blocked.get('attempts',0))+1,6)
                until=time.time()+min(60*2**(attempts-1),3600)
                retry=safe.get('Retry-After')
                if retry:
                    try:
                        seconds=float(retry)
                        if not math.isfinite(seconds):raise ValueError('Invalid Retry-After')
                        until=time.time()+max(0,seconds)
                    except ValueError:
                        try:until=parsedate_to_datetime(retry).timestamp()
                        except (ValueError,TypeError):pass
                if primary:
                    try:until=max(until,float(safe.get('X-RateLimit-Reset','0')))
                    except ValueError:pass
                kind='primary_api_limit' if primary else 'temporary_throttle'
                save(pause,{'until':until,'status':response.status_code,'kind':kind,'headers':safe,'message':message,'attempts':attempts})
                raise ValueError('GITHUB_'+kind.upper()+'_UNTIL_'+str(int(until)))
            if response.status_code in (502,503,504) and attempt==0 and deadline-time.monotonic()>1:continue
            if response.status_code==304 and entry:
                body=base64.b64decode(entry['body'])
                if sha256(body).hexdigest()!=entry['sha256']:raise ValueError('GITHUB_CACHE_HASH_MISMATCH')
                entry['at']=time.time();save(cache,entry)
                return Reply(body,entry['headers'],entry['at'],'etag_revalidated')
            if response.status_code!=200:raise ValueError('GITHUB_HTTP_'+str(response.status_code))
            if len(response.content)>1500000:raise ValueError('GITHUB_RESPONSE_TOO_LARGE')
            response.json()
            now=time.time();save(cache,dict(body=base64.b64encode(response.content).decode(),sha256=sha256(response.content).hexdigest(),headers=safe,at=now))
            return Reply(response.content,safe,now,'network')
    finally:lock.release()
