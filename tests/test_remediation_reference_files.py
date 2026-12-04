from contextlib import nullcontext
from copy import deepcopy
from hashlib import sha256
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from backend import remediation_api as api
from backend.team_api import require_user
from evidence_collectors import source_intake


def test_reference_files_preserve_submission_and_respect_scope(monkeypatch, tmp_path):
    assessment, finding, action_id, assignee, consultant = [uuid4() for _ in range(5)]
    actor = {'user_id': consultant, 'role': 'consultant'}
    original_action = {
        'action_id': str(action_id), 'assignee': str(assignee),
        'state': 'AWAITING_VERIFICATION', 'submitted_token': 'submitted',
        'evidence': [{'evidence_id': 'receipt', 'sha256_hash': 'receipt-hash'}],
        'verifications': [],
    }
    document = {'actions': [deepcopy(original_action)], 'history': [{'command': 'approve'}]}
    version = 5

    class Connection:
        def cursor(self):
            return nullcontext(self)

        def execute(self, statement, args):
            assert args == (assessment, finding, 'finding')
            self.row = (version, deepcopy(document)) if 'SELECT version' in statement else (deepcopy(document),)

        def fetchone(self):
            return self.row

    def membership(aid, user):
        if aid != assessment:
            raise HTTPException(403)
        return user['role']

    def save(_cur, aid, fid, updated_version, updated_document):
        nonlocal document, version
        assert (aid, fid, updated_version) == (assessment, finding, version)
        document = updated_document
        version += 1

    monkeypatch.setattr(api, 'get_connection', lambda: nullcontext(Connection()))
    monkeypatch.setattr(api, 'membership', membership)
    monkeypatch.setattr(api, 'save', save)
    monkeypatch.setattr(source_intake, 'ORIGINALS', tmp_path)
    app = FastAPI()
    app.include_router(api.router)
    app.dependency_overrides[require_user] = lambda: actor.copy()
    client = TestClient(app)
    base = f'/api/assessments/{assessment}/remediation/findings/{finding}/actions/{action_id}/reference-files'
    payload = b'{"report":"' + b'x' * 110_000 + b'"}'
    digest = sha256(payload).hexdigest()

    def upload(raw=payload):
        return client.post(base, files={'file': ('report.json', raw, 'application/json')},
                           data={'note': 'Before and after package report'})

    assert upload(b'[]').status_code == 422
    registered = upload()
    assert registered.status_code == 201
    assert registered.json()['reference']['sha256'] == digest
    assert registered.json()['reused'] is False
    assert upload().json()['reused'] is True and version == 6
    reference = document['actions'][0].pop('reference_files')
    assert document['actions'][0] == original_action
    document['actions'][0]['reference_files'] = reference
    assert [event['command'] for event in document['history']] == ['approve', 'add_reference_file']

    url = f'{base}/{digest}'
    assert client.get(url.replace(str(assessment), str(uuid4()))).status_code == 403
    assert client.get(url.replace(str(action_id), str(uuid4()))).status_code == 404
    actor.update(user_id=uuid4(), role='operator')
    assert upload().status_code == 403
    assert client.get(url).status_code == 404
    actor.update(user_id=assignee)
    assert client.get(url).content == payload
    actor.update(user_id=uuid4(), role='verifier')
    assert client.get(url).content == payload
    source_intake.original_path(assessment, digest).write_bytes(b'tampered')
    assert client.get(url).status_code == 409
