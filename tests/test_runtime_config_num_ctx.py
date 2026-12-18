"""Tests for unified Ollama num_ctx and timeout configuration."""

from __future__ import annotations

import json

import pytest

from agent_core import development_lab, graph_builder, react_collection, runtime_config


def test_runtime_config_defaults_and_clamping(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OLLAMA_NUM_CTX", raising=False)
    monkeypatch.delenv("ISO_EVALUATION_TIMEOUT_SECONDS", raising=False)
    monkeypatch.delenv("ISO_PROPOSAL_TIMEOUT_SECONDS", raising=False)

    assert runtime_config.ollama_num_ctx() == 16384
    assert runtime_config.evaluation_timeout_seconds() == 45.0
    assert runtime_config.proposal_timeout_seconds() == 180.0

    assert runtime_config.ollama_num_ctx(4096) == 4096
    assert runtime_config.ollama_num_ctx(8192) == 8192
    monkeypatch.setenv("ISO_EVALUATION_TIMEOUT_SECONDS", "NaN")
    monkeypatch.setenv("ISO_PROPOSAL_TIMEOUT_SECONDS", "inf")
    assert runtime_config.evaluation_timeout_seconds() == 45
    assert runtime_config.proposal_timeout_seconds() == 180
    monkeypatch.setenv("ISO_EVALUATION_TIMEOUT_SECONDS", "80")
    assert graph_builder.evaluation_timeout({}) == 80
    monkeypatch.setenv("OLLAMA_NUM_CTX", "24576")
    assert runtime_config.ollama_num_ctx() == 24576

    monkeypatch.setenv("OLLAMA_NUM_CTX", "512")
    assert runtime_config.ollama_num_ctx() == runtime_config.MIN_OLLAMA_NUM_CTX

    monkeypatch.setenv("OLLAMA_NUM_CTX", "999999")
    assert runtime_config.ollama_num_ctx() == runtime_config.MAX_OLLAMA_NUM_CTX

    monkeypatch.setenv("OLLAMA_NUM_CTX", "invalid-number")
    assert runtime_config.ollama_num_ctx() == runtime_config.DEFAULT_OLLAMA_NUM_CTX


def test_select_tool_and_evaluate_share_unified_num_ctx(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OLLAMA_NUM_CTX", "20480")
    seen_ctx: list[int] = []

    class FakeClient:
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

        def chat(self, **kwargs: object) -> dict[str, object]:
            options = kwargs["options"]
            assert isinstance(options, dict)
            seen_ctx.append(int(options["num_ctx"]))
            messages = kwargs["messages"]
            assert isinstance(messages, list)
            system_text = str(messages[0]["content"])
            if "Chọn bước thu nguồn" in system_text:
                return {
                    "message": {
                        "content": json.dumps(
                            {"tool": "read_configuration", "reason": "Đọc nguồn cấu hình."}
                        )
                    }
                }
            return {
                "message": {
                    "content": json.dumps(
                        {
                            "status": "Compliant",
                            "confidence": 0.9,
                            "rationale": "Đủ bằng chứng theo tiêu chí.",
                            "evidence_ids": ["EV-1"],
                        }
                    )
                }
            }

    monkeypatch.setattr(react_collection.ollama, "Client", FakeClient)
    monkeypatch.setattr(graph_builder.ollama, "Client", FakeClient)

    decision = react_collection.select_tool(
        {
            "control_id": "A.8.9",
            "objective": "Kiểm tra cấu hình baseline.",
            "react_observations": [],
        },
        ["read_configuration"],
        timeout=10,
    )
    assert decision.tool == "read_configuration"

    state = {
        "assessment_id": "test-assessment",
        "control_id": "A.8.9",
        "control_name": "Configuration management",
        "objective": "Kiểm tra cấu hình baseline.",
        "pass_criteria": ["Có tài liệu cấu hình được duyệt."],
        "collected_evidences": [
            {
                "evidence_id": "EV-1",
                "evidence_type": "CONFIG",
                "source": "doc://baseline.json",
                "content": '{"screen_lock_seconds": 300}',
            }
        ],
        "audit_trail": [],
    }
    evaluated = graph_builder.node_evaluate(state)
    assert evaluated["compliance_status"] == "Compliant"
    assert seen_ctx == [20480, 20480]
    assert any("CONTEXT 20480" in entry for entry in evaluated["audit_trail"])


def test_development_lab_uses_unified_num_ctx(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OLLAMA_NUM_CTX", "20480")
    captured: dict[str, object] = {}

    class FakeResponse:
        def raise_for_status(self) -> None:
            pass

        def json(self) -> dict[str, str]:
            return {
                "response": json.dumps(
                    {
                        "checks": [
                            {
                                "criterion_index": 0,
                                "verdict": "met",
                                "rationale": "Quan sát thấy cấu hình đúng chuẩn.",
                                "source_files": ["sample.json"],
                            }
                        ]
                    }
                )
            }

    def fake_post(url: str, *, json: dict[str, object], timeout: int) -> FakeResponse:
        captured["options"] = json["options"]
        return FakeResponse()

    monkeypatch.setattr(development_lab.requests, "post", fake_post)
    case = {
        "control_id": "A.8.9",
        "criteria": ["Kiểm tra tiêu chí mẫu"],
        "artifacts": [{"filename": "sample.json", "sha256": "a" * 64, "content": "{}"}],
    }
    res = development_lab.evaluate(case, "qwen2.5:7b")
    assert res["error"] is None
    assert captured["options"]["num_ctx"] == 20480  # type: ignore[index]
