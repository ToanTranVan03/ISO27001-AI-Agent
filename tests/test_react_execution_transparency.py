from __future__ import annotations
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from agent_core import graph_builder
from agent_core.react_trace import summarize_execution_trace
from backend import team_api, teamwork
from backend.main import app


@pytest.mark.parametrize('reason', ['Cần đối chiếu 检查运行时的系统配置', 'Cần đọc следующий шаг'])
def test_mixed_language_description_preserves_raw_trace(reason):
    original = ['REACT SELECT live_os_configuration: ' + reason]
    result = summarize_execution_trace(original)
    step = result['react_steps'][0]
    assert step['description_fallback'] is True
    assert step['raw_reason'] == reason
    assert 'Mô tả phép đọc: Đọc thông tin nhận diện' in step['summary']
    assert reason not in step['summary']
    assert original == ['REACT SELECT live_os_configuration: ' + reason]

def test_summarize_execution_trace_detects_react_ollama_phases() -> None:
    trail = [
        "PLAN",
        "REACT SELECT read_inventory: Cần đọc danh sách gói cài đặt.",
        (
            'REACT OBSERVE {"tool":"read_inventory","status":"new_sources",'
            '"evidence_ids":["EV-01"],"observed_at":"2026-12-11T09:00:00Z"}'
        ),
        "REACT STOP: model_finished: Đủ nguồn để đánh giá.",
        "EVALUATE",
        "VERIFY",
        "REPORT",
    ]
    summary = summarize_execution_trace(trail)
    assert summary["execution_mode"] == "REACT_TRACE"
    assert summary["degraded"] is False
    assert summary["degraded_reason"] is None
    assert [step["phase_label"] for step in summary["react_steps"]] == [
        "Suy luận",
        "Hành động",
        "Quan sát",
        "Suy luận",
        "Xác minh",
    ]
    assert summary["react_steps"][2]["evidence_ids"] == ["EV-01"]

def test_summarize_execution_trace_flags_degraded_model_error_and_linear_legacy() -> None:
    degraded = summarize_execution_trace(
        [
            "PLAN",
            'REACT DECISION {"outcome":"provider_error","detail":"Connection refused"}',
            "REACT STOP: provider_error: Ollama offline",
            "EVALUATE NO USER EVIDENCE; NO MODEL CALL",
            "VERIFY",
            "REPORT",
        ]
    )
    assert degraded["execution_mode"] == "REACT_DEGRADED_MODEL_ERROR"
    assert degraded["degraded"] is True
    assert "không phải do thiếu tài liệu" in str(degraded["degraded_reason"])

    linear = summarize_execution_trace(
        ["PLAN", "COLLECT", "EVALUATE", "VERIFY", "REPORT"]
    )
    assert linear["execution_mode"] == "LEGACY_TRACE_UNKNOWN"
    assert linear["degraded"] is False

def test_job_report_endpoint_exposes_execution_mode_and_vietnamese_steps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    job_id = str(uuid4())
    assessment_id = str(uuid4())
    monkeypatch.setattr(team_api, "require_campaign", lambda *_: None)
    monkeypatch.setattr(
        teamwork,
        "get_job",
        lambda _jid: {
            "job_id": job_id,
            "assessment_id": assessment_id,
            "control_id": "A.6.1",
            "status": "SUCCEEDED",
        },
    )
    monkeypatch.setattr(
        teamwork,
        "get_job_evaluation",
        lambda _jid: {
            "evaluation_id": str(uuid4()),
            "conclusion": "Insufficient Evidence",
            "rationale": "Chưa có nguồn người dùng.",
            "evidence_ids": [],
            "audit_trail": [
                "PLAN",
                'REACT DECISION {"outcome":"time_limit"}',
                "REACT STOP: time_limit: Exceeded 35s",
                "VERIFY",
                "REPORT",
            ],
        },
    )
    app.dependency_overrides[team_api.require_user] = lambda: {
        "user_id": "u-test",
        "role": "admin",
    }
    try:
        with TestClient(app) as client:
            resp = client.get(f"/api/jobs/{job_id}/report")
            assert resp.status_code == 200
            body = resp.json()
            assert body["execution_mode"] == "REACT_DEGRADED_MODEL_ERROR"
            assert body["execution_degraded"] is True
            assert body["execution_degraded_reason"]
            assert any(step["phase_label"] == "Xác minh" for step in body["react_steps"])
    finally:
        app.dependency_overrides.pop(team_api.require_user, None)
