import json

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from scripts.qa_observation import install_observer


def test_observer_refuses_non_disposable_environment(tmp_path, monkeypatch):
    monkeypatch.delenv('ISO_ISOLATED_TEST', raising=False)
    with pytest.raises(ValueError):
        install_observer(FastAPI(), tmp_path)
    monkeypatch.setenv('ISO_ISOLATED_TEST', '1')
    monkeypatch.setenv('ISO_ISOLATED_DBNAME', 'main')
    with pytest.raises(ValueError):
        install_observer(FastAPI(), tmp_path)


def test_observer_preserves_denial_and_never_writes_auth_or_payload(tmp_path, monkeypatch):
    monkeypatch.setenv('ISO_ISOLATED_TEST', '1')
    monkeypatch.setenv('ISO_ISOLATED_DBNAME', 'iso_acceptance_123456abcdef')
    from backend import teamwork
    monkeypatch.setattr(teamwork, 'get_user_from_token', lambda token: {'user_id': 'test-id', 'role': 'assessor'})
    app = FastAPI()

    @app.post('/denied')
    def denied():
        raise HTTPException(403, 'Denied by the real endpoint')

    install_observer(app, tmp_path)
    result = TestClient(app).post('/denied', headers={'Authorization': 'Bearer PRIVATE_TEST_MARKER'}, json={'private': 'PRIVATE_BODY_MARKER'})
    assert result.status_code == 403
    assert result.json()['detail'] == 'Denied by the real endpoint'
    text = (tmp_path / 'qa-requests.jsonl').read_text(encoding='utf-8')
    assert 'PRIVATE_TEST_MARKER' not in text and 'PRIVATE_BODY_MARKER' not in text
    assert json.loads(text)['global_role'] == 'assessor'
    assert json.loads(text)['status'] == 403
