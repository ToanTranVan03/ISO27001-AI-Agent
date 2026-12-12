"""Record loopback Ollama transport for explicitly synthetic acceptance runs only."""
from datetime import datetime, timezone
from hashlib import sha256
import json


def recorder(path):
    def record(response):
        response.read()
        request=json.loads(response.request.content)
        control=None
        try:control=json.loads(request['messages'][-1]['content']).get('control')
        except (ValueError,KeyError,IndexError,TypeError):pass
        try:body=response.json()
        except ValueError:body={}
        event=dict(recorded_at=datetime.now(timezone.utc).isoformat(),path=response.request.url.path,
            status_code=response.status_code,control_id=control,requested_model=request.get('model'),
            returned_model=body.get('model'),request_sha256=sha256(response.request.content).hexdigest(),
            response_sha256=sha256(response.content).hexdigest(),response=body,
            scope='Synthetic isolated acceptance; no expert grading')
        with path.open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
    return record
