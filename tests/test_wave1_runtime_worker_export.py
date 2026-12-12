"""Wave 1 unit tests: runtime_config, /api/evaluate ReAct, worker recovery, and export details."""

from __future__ import annotations

import csv
import json
from contextlib import contextmanager
from copy import deepcopy
from io import BytesIO, StringIO
from uuid import UUID

from fastapi.testclient import TestClient
from openpyxl import load_workbook
from pypdf import PdfReader

from agent_core import graph_builder, react_collection, runtime_config
from agent_core.control_matrix import TRACE as RECORD_TRACE
from backend import batch_work, main, remediation_api, team_api, teamwork
from backend.remediation_detail_helpers import (
    extract_problematic_ids_from_report,
    extract_source_locations_from_evidence_text,
    format_location,
)
from backend.remediation_document_export import pdf_report, xlsx_report
from backend.remediation_export import csv_report, print_report


def test_runtime_config_defaults_overrides_and_fallbacks(monkeypatch):
    for key in (
        "OLLAMA_NUM_CTX",
        "ISO_REACT_DEADLINE_SECONDS",
        "ISO_EVALUATION_TIMEOUT_SECONDS",
        "ISO_PROPOSAL_TIMEOUT_SECONDS",
    ):
        monkeypatch.delenv(key, raising=False)

    assert runtime_config.ollama_num_ctx() == 8192
    assert runtime_config.react_deadline_seconds() == 35.0
    assert runtime_config.evaluation_timeout_seconds() == 45.0
    assert runtime_config.proposal_timeout_seconds() == 180.0

    monkeypatch.setenv("OLLAMA_NUM_CTX", "12288")
    monkeypatch.setenv("ISO_REACT_DEADLINE_SECONDS", "125")
    monkeypatch.setenv("ISO_EVALUATION_TIMEOUT_SECONDS", "95.5")
    monkeypatch.setenv("ISO_PROPOSAL_TIMEOUT_SECONDS", "240")
    assert runtime_config.ollama_num_ctx() == 12288
    assert runtime_config.react_deadline_seconds() == 125.0
    assert runtime_config.evaluation_timeout_seconds() == 95.5
    assert runtime_config.proposal_timeout_seconds() == 240.0

    for bad_ctx in ("abc", "0", "-512", "999999"):
        monkeypatch.setenv("OLLAMA_NUM_CTX", bad_ctx)
        assert runtime_config.ollama_num_ctx() == 8192

    for bad_timeout in ("not-a-number", "0", "-10", "nan", "9999"):
        monkeypatch.setenv("ISO_REACT_DEADLINE_SECONDS", bad_timeout)
        monkeypatch.setenv("ISO_EVALUATION_TIMEOUT_SECONDS", bad_timeout)
        monkeypatch.setenv("ISO_PROPOSAL_TIMEOUT_SECONDS", bad_timeout)
        assert runtime_config.react_deadline_seconds() == 35.0
        assert runtime_config.evaluation_timeout_seconds() == 45.0
        assert runtime_config.proposal_timeout_seconds() == 180.0


def test_unified_num_ctx_and_timeouts_across_all_ollama_call_sites(monkeypatch):
    monkeypatch.setenv("OLLAMA_NUM_CTX", "12288")
    monkeypatch.setenv("ISO_EVALUATION_TIMEOUT_SECONDS", "77")
    monkeypatch.setenv("ISO_PROPOSAL_TIMEOUT_SECONDS", "210")

    recorded_ollama_calls: list[dict] = []

    class FakeOllamaClient:
        def __init__(self, *, host=None, timeout=None):
            self.host = host
            self.timeout = timeout

        def chat(self, *, model, messages, format=None, options=None):
            recorded_ollama_calls.append(
                {
                    "timeout": self.timeout,
                    "options": dict(options or {}),
                    "system": messages[0]["content"],
                }
            )
            if "tool_descriptions" in messages[1]["content"]:
                return {
                    "message": {
                        "content": json.dumps({"tool": "finish", "reason": "Đủ nguồn."})
                    }
                }
            content_raw = messages[1]["content"]
            if "previous_attempt_blocked" in content_raw or "rubric_version" in content_raw:
                return {
                    "message": {
                        "content": json.dumps(
                            {
                                "criteria": [
                                    {
                                        "criterion_id": "periodic_vulnerability_scan",
                                        "conclusion": "Insufficient Evidence",
                                        "evidence_ids": ["EV-SCAN-1"],
                                    }
                                ]
                            }
                        )
                    }
                }
            return {
                "message": {
                    "content": json.dumps(
                        {
                            "status": "Partially Compliant",
                            "confidence": 0.85,
                            "rationale": "Đạt một phần theo rubric.",
                            "evidence_ids": ["EV-1"],
                        }
                    )
                }
            }

    monkeypatch.setattr(react_collection.ollama, "Client", FakeOllamaClient)
    monkeypatch.setattr(graph_builder.ollama, "Client", FakeOllamaClient)

    react_collection.select_tool(
        {"control_id": "A.8.8", "objective": "Vá lỗi", "react_observations": []},
        ["read_configuration"],
        timeout=25.0,
    )

    monkeypatch.setattr(graph_builder, "get_rubric", lambda *_: None)
    eval_trail: list[str] = []
    eval_state: graph_builder.AgentState = {
        "control_id": "A.6.1",
        "control_name": "Screening",
        "objective": "Sàng lọc nhân sự",
        "collected_evidences": [{"evidence_id": "EV-1", "content": "Hồ sơ sàng lọc"}],
        "deterministic_rule": {},
        "audit_trail": eval_trail,
        "assessment_id": "",
        "source_mode": "shared_lab",
        "company_evaluation": {},
        "compliance_status": "UNKNOWN",
        "confidence": 0.0,
        "rationale": "",
        "validated_evidence_ids": [],
        "proposed_evidence_ids": [],
    }
    graph_builder.node_evaluate(eval_state)
    assert "CONTEXT 12288;" in " ".join(eval_trail)

    a88_state = {"audit_trail": [], "react_recheck": False}
    graph_builder.evaluate_a88_model(
        a88_state,
        "a88-v1",
        [
            {
                "criterion_id": "periodic_vulnerability_scan",
                "evidence_ids": ["EV-SCAN-1"],
                "rationale": "Thiếu biên nhận quét định kỳ",
                "missing_evidence": ["periodic_scan"],
                "conclusion": "Insufficient Evidence",
            }
        ],
    )

    import requests

    recorded_proposal_calls: list[dict] = []

    class FakeResp:
        def raise_for_status(self):
            return None

        def json(self):
            proposal = {
                "title": "Thiết lập quét lỗ hổng định kỳ A.8.8",
                "problem": "Thiếu hồ sơ quét định kỳ trên máy chủ thử nghiệm",
                "possible_causes": "Chưa cấu hình lịch quét hàng tuần trong cron",
                "objective": "Bật quét định kỳ và lưu biên nhận đầy đủ",
                "rationale": "Đáp ứng tiêu chí đánh giá A.8.8 theo chính sách",
                "target_location": "Máy chủ Debian",
                "department": "Vận hành IT",
                "priority": "high",
                "estimated_effort": "Khoảng 2 giờ cấu hình",
                "resources": "Trình quét lỗ hổng",
                "steps": "1. Lập lịch quét tự động.\n2. Lưu biên nhận kết quả quét.",
                "acceptance": "Có biên nhận quét định kỳ và kiểm tra lại.",
                "required_evidence": "Biên nhận quét lỗ hổng mới nhất",
                "recheck_method": "Đọc lại biên nhận sau khi chạy quét",
                "tasks": ["Cấu hình lịch quét định kỳ hàng tuần"],
                "clarification_questions": [],
            }
            return {"message": {"content": json.dumps(proposal, ensure_ascii=False)}}

    def fake_post(url, *, timeout=None, json=None):
        recorded_proposal_calls.append({"url": url, "timeout": timeout, "options": json["options"]})
        return FakeResp()

    monkeypatch.setattr(requests, "post", fake_post)
    monkeypatch.setattr(remediation_api, "membership", lambda *_: "consultant")
    monkeypatch.setattr(remediation_api, "require_consultant", lambda *_: None)
    finding_doc = {
        "control_id": "A.8.8",
        "description": "Thiếu quét lỗ hổng định kỳ",
        "location": "Lab Debian",
        "risk": "high",
        "root_cause": "Chưa cấu hình cron",
        "actions": [],
        "history": [],
        "baseline": {
            "review_token": "tok-1",
            "conclusion": "Non-Compliant",
            "criteria": ["Quét định kỳ"],
        },
        "rubric_sha256": "rub-1",
    }
    monkeypatch.setattr(
        remediation_api,
        "read",
        lambda cur, aid, fid, ver=None: (1, deepcopy(finding_doc)),
    )
    monkeypatch.setattr(remediation_api, "save", lambda cur, aid, fid, ver, doc: doc)
    monkeypatch.setattr(
        remediation_api,
        "scope_control",
        lambda aid, cid, user: (
            {
                "review_token": "tok-1",
                "expected_evidence_types": ["EVID_TECH_VULN_CONFIG"],
                "evidence": [
                    {
                        "evidence_id": "EV-1",
                        "is_synthetic": False,
                        "source_quality": {"usable": True},
                    }
                ],
            },
            {"rubric_sha256": "rub-1"},
        ),
    )

    class FakeCur:
        def execute(self, sql, params=None):
            self._sql = sql

        def fetchall(self):
            if "governance_records" in self._sql:
                return []
            return [("EV-1", "Noi dung quet cu")]

    class FakeConn:
        def cursor(self):
            @contextmanager
            def _cm():
                yield FakeCur()

            return _cm()

    @contextmanager
    def fake_conn():
        yield FakeConn()

    monkeypatch.setattr(remediation_api, "get_connection", fake_conn)
    remediation_api.ai_proposal(
        UUID(int=1),
        UUID(int=2),
        remediation_api.Expected(expected_version=1),
        user={"user_id": "u-1", "role": "admin"},
    )

    assert len(recorded_ollama_calls) == 3
    assert all(call["options"]["num_ctx"] == 12288 for call in recorded_ollama_calls)
    assert recorded_ollama_calls[1]["timeout"] == 77.0
    assert recorded_ollama_calls[2]["timeout"] == 77.0
    assert recorded_proposal_calls[0]["options"]["num_ctx"] == 12288
    assert recorded_proposal_calls[0]["timeout"] == 210.0


def test_evaluate_endpoint_supports_react_enabled_and_preserves_default(monkeypatch):
    captured_states: list[dict] = []
    claim_calls: list[tuple] = []
    monkeypatch.setattr(main.database, "initialize_database", lambda: None)
    monkeypatch.setattr(
        main,
        "resolve_company",
        lambda *args: "00000000-0000-0000-0000-000000000001",
    )
    monkeypatch.setattr(
        main.database,
        "get_control",
        lambda cid: {"control_id": cid, "name": "Control", "objective": "Objective"},
    )
    monkeypatch.setattr(main.teamwork, "inventory_mode", lambda *_: "client")
    def fake_claim(*args):
        claim_calls.append(args)
        return {"job_id": f"job-{len(claim_calls)}"}

    monkeypatch.setattr(main.teamwork, "claim_job", fake_claim)
    monkeypatch.setattr(main.teamwork, "finish_job", lambda *args: None)

    def fake_invoke(state):
        captured_states.append(dict(state))
        observe_line = "REACT OBSERVE " + json.dumps(
            {
                "tool": "read_configuration",
                "status": "new_sources",
                "evidence_ids": ["EV-1"],
                "observed_at": "2026-12-12T00:00:00Z",
            }
        )
        trail = (
            [
                "PLAN USER_EVIDENCE_ONLY",
                "REACT SELECT read_configuration: Đọc hồ sơ cấu hình.",
                observe_line,
                "REACT STOP: model_finished: Đủ nguồn.",
                "EVALUATE",
                "VERIFY",
                "REPORT",
            ]
            if state.get("react_enabled")
            else ["PLAN", "COLLECT", "EVALUATE", "VERIFY", "REPORT"]
        )
        return {
            **state,
            "compliance_status": "Compliant",
            "confidence": 0.9,
            "rationale": "Đủ bằng chứng.",
            "validated_evidence_ids": ["EV-1"],
            "audit_trail": trail,
        }

    monkeypatch.setattr(main.agent_graph, "invoke", fake_invoke)
    main.app.dependency_overrides[main.require_user] = lambda: {"user_id": "u-1", "role": "admin"}
    try:
        with TestClient(main.app) as client:
            res_default = client.post("/api/evaluate", json={"control_id": "A.8.8"})
            res_react = client.post(
                "/api/evaluate",
                json={"control_id": "A.8.8", "react_enabled": True},
            )
    finally:
        main.app.dependency_overrides.clear()

    assert res_default.status_code == 200
    body_default = res_default.json()
    assert body_default["react_enabled"] is False
    assert body_default["execution_mode"] == "LEGACY_TRACE_UNKNOWN"
    assert len(claim_calls[0]) == 3

    assert res_react.status_code == 200
    body_react = res_react.json()
    assert body_react["react_enabled"] is True
    assert body_react["execution_mode"] == "REACT_TRACE"
    assert any(step["phase_label"] == "Suy luận" for step in body_react["react_trace_vi"])
    assert any(step["phase_label"] == "Quan sát" for step in body_react["react_trace_vi"])
    assert len(claim_calls[1]) == 4 and claim_calls[1][3] is True
    assert captured_states[0]["react_enabled"] is False
    assert captured_states[1]["react_enabled"] is True


def test_recover_interrupted_jobs_logs_events_and_restarts_executor(monkeypatch):
    executed_sql: list[tuple[str, tuple | None]] = []
    logged_events: list[tuple] = []

    class FakeCur:
        def execute(self, sql, params=None):
            executed_sql.append((sql, params))
            self._sql = sql

        def fetchall(self):
            if "UPDATE agent_jobs" in self._sql:
                return [("job-1", "aid-1", "A.8.8", "user-1", True)]
            if "UPDATE control_progress" in self._sql:
                return [("aid-1", "A.8.8")]
            if "UPDATE assessment_batches" in self._sql:
                return [("batch-1", "aid-1", "user-1")]
            return []

        def fetchone(self):
            if "to_regclass" in self._sql:
                return ("assessment_batches",)
            return None

    class FakeConn:
        def cursor(self):
            @contextmanager
            def _cm():
                yield FakeCur()

            return _cm()

    @contextmanager
    def fake_conn():
        yield FakeConn()

    monkeypatch.setattr(teamwork, "get_connection", fake_conn)
    monkeypatch.setattr(
        teamwork,
        "log_event",
        lambda cur, aid, cid, uid, ev, details=None: logged_events.append(
            (aid, cid, uid, ev, details)
        ),
    )
    summary = teamwork.recover_interrupted_jobs()
    expected_summary = {"jobs_interrupted": 1, "controls_unlocked": 1, "batches_interrupted": 1}
    assert summary == expected_summary
    assert any(
        ev[3] == "JOB_INTERRUPTED" and ev[4]["evidence_only"] is True
        for ev in logged_events
    )
    assert any(
        ev[3] == "SOURCE_BATCH_INTERRUPTED" and ev[4]["batch_id"] == "batch-1"
        for ev in logged_events
    )
    assert batch_work

    # Verify executor can shut down and restart cleanly while preserving object identity.
    executor_obj = team_api.executor
    team_api.shutdown_executor(wait=True)
    assert team_api.executor._shutdown is True
    restarted = team_api.start_executor()
    assert restarted is executor_obj
    assert restarted._shutdown is False
    assert restarted.submit(lambda: 42).result(timeout=5) == 42
    team_api.shutdown_executor(wait=True)


def test_detail_helpers_and_exports_include_a6_a7_a8_problematic_ids_and_locations():
    record_report = {
        "protocol": "control-record-evidence-v2",
        "control_id": "A.6.3",
        "criteria": [
            {
                "criterion_id": "A.6.3:1",
                "description": "Đào tạo an toàn thông tin",
                "observations": [
                    {
                        "evidence_id": "WEB-A6",
                        "fields": ["facts.trained_employees", "facts.active_employees"],
                        "problematic_ids": ["EMP-004", "EMP-019"],
                    }
                ],
            }
        ],
    }
    prob_ids, prob_details = extract_problematic_ids_from_report(record_report)
    assert prob_ids == ["EMP-004", "EMP-019"]
    assert prob_details[0]["criterion_id"] == "A.6.3:1"

    extracted_payload = json.dumps(
        {
            "file": "hr-training.xlsx",
            "source_locations": {
                "entries": [
                    {"location": {"sheet": "Training", "cell": "C5"}, "value": "EMP-004 chưa học"},
                    {"location": {"line_end": 12, "column": 3}, "value": "SITE-HN-01"},
                ]
            },
        },
        ensure_ascii=False,
    )
    locs = extract_source_locations_from_evidence_text("WEB-A6", extracted_payload)
    assert locs[0]["location_label"] == "Sheet Training!C5"
    assert locs[1]["location_label"] == "Dòng 12, Cột 3"
    assert format_location({"page": 4}) == "Trang 4"
    assert format_location({"json_pointer": "/rules/0"}) == "JSON /rules/0"

    def make_finding(fid, cid, prob_list, loc_items):
        action = dict(
            action_id=f"act-{cid}",
            title=f"Khắc phục {cid}",
            state="IN_PROGRESS",
            department="IT",
            assignee="op-1",
            due_date="2026-12-20",
            priority="high",
            steps="Thực hiện rà soát.",
            acceptance="Có bằng chứng xác minh.",
            resources="Nhân sự vận hành",
            proposal_origin="CONSULTANT_DRAFT",
            tasks=[dict(task_id=f"t-{cid}", title="Bước 1", done=False)],
            evidence=[dict(evidence_id=f"after-{cid}", sha256_hash="h" * 64)],
            verifications=[],
            objective="Đạt yêu cầu kiểm soát",
            required_evidence="Tệp xuất cấu trúc",
            recheck_method="Đối chiếu đối tượng",
        )
        doc = dict(
            finding_id=fid,
            control_id=cid,
            description=f"Phát hiện tại {cid}",
            location="Hệ thống thử nghiệm",
            root_cause="Chưa xác nhận",
            risk="medium",
            actions=[action],
            baseline=dict(
                conclusion="Non-Compliant",
                review_token="tok-1",
                criteria=[f"Tiêu chí {cid}"],
                evidence=[dict(evidence_id=f"ev-{cid}", sha256_hash="a" * 64)],
            ),
        )
        return dict(
            record_id=fid,
            document=doc,
            current_conclusion="Non-Compliant",
            current_human_conclusion=None,
            current_review_token="tok-1",
            verification_stale=False,
            problematic_ids=prob_list,
            problematic_details=[{"criterion_id": f"{cid}:1", "problematic_ids": prob_list}],
            source_locations=loc_items,
        )

    report = {
        "assessment_id": "camp-detail-1",
        "total_actions": 3,
        "overdue": 0,
        "by_state": {"IN_PROGRESS": 3},
        "context": [{"document": {"name": "Công ty Kiểm Thử 56", "isms_scope": "A.6, A.7, A.8"}}],
        "records": [
            make_finding(
                "f-a6",
                "A.6.3",
                ["EMP-004", "=cmd()"],
                [
                    {
                        "evidence_id": "EV-A6",
                        "file": "training.xlsx",
                        "location": {"sheet": "HR", "cell": "B9"},
                        "preview": "EMP-004",
                    }
                ],
            ),
            make_finding(
                "f-a7",
                "A.7.2",
                ["SITE-HN-01"],
                [
                    {
                        "evidence_id": "EV-A7",
                        "file": "physical.pdf",
                        "location": {"page": 3},
                        "preview": "SITE-HN-01",
                    }
                ],
            ),
            make_finding(
                "f-a8",
                "A.8.8",
                ["SRV-WEB-03"],
                [
                    {
                        "evidence_id": "EV-A8",
                        "file": "vuln.json",
                        "location": {"json_pointer": "/assets/2"},
                        "preview": "SRV-WEB-03",
                    }
                ],
            ),
        ],
    }
    before = deepcopy(report)

    wb = load_workbook(BytesIO(xlsx_report(report)), data_only=False)
    assert "Doi_tuong_&_Toa_do_nguon" in wb.sheetnames
    detail_ws = wb["Doi_tuong_&_Toa_do_nguon"]
    detail_rows = list(detail_ws.iter_rows(min_row=2, values_only=True))
    joined_groups = {r[0] for r in detail_rows}
    assert joined_groups == {"A.6 (Con người)", "A.7 (Vật lý)", "A.8 (Công nghệ)"}
    prob_cells = [r[4] for r in detail_rows]
    assert any("EMP-004" in c and "=cmd()" in c for c in prob_cells)
    loc_cells = {r[7] for r in detail_rows}
    assert {"Sheet HR!B9", "Trang 3", "JSON /assets/2"} <= loc_cells

    pages = PdfReader(BytesIO(pdf_report(report))).pages
    pdf_text = "\n".join(page.extract_text() for page in pages)
    expected_tokens = (
        "EMP-004",
        "SITE-HN-01",
        "SRV-WEB-03",
        "Sheet HR!B9",
        "Trang 3",
        "JSON /assets/2",
    )
    for token in expected_tokens:
        assert token in pdf_text

    csv_rows = list(csv.reader(StringIO(csv_report(report).lstrip("\ufeff"))))
    assert csv_rows[0][-3:] == ["Objective", "Required evidence", "Recheck method"]
    assert "Problematic IDs" in csv_rows[0] and "Source locations" in csv_rows[0]
    prob_idx = csv_rows[0].index("Problematic IDs")
    loc_idx = csv_rows[0].index("Source locations")
    assert "EMP-004" in csv_rows[1][prob_idx]
    assert "Sheet HR!B9" in csv_rows[1][loc_idx]

    html = print_report(report)
    assert "EMP-004" in html and "SITE-HN-01" in html and "SRV-WEB-03" in html
    assert "Sheet HR!B9" in html and "Trang 3" in html and "JSON /assets/2" in html
    assert report == before


def test_remediation_report_endpoint_attaches_problematic_ids_and_source_locations(monkeypatch):
    aid = UUID(int=11)
    user = {"user_id": "u-1", "role": "admin"}
    monkeypatch.setattr(
        remediation_api,
        "board",
        lambda *_: {
            "records": [
                {
                    "kind": "finding",
                    "record_id": "f-1",
                    "document": {
                        "finding_id": "f-1",
                        "control_id": "A.8.8",
                        "description": "Thiếu vá gói",
                        "location": "Container",
                        "root_cause": "Chưa chạy",
                        "actions": [],
                        "baseline": {
                            "conclusion": "Non-Compliant",
                            "review_token": "tok-1",
                            "criteria": ["C1"],
                            "evidence": [{"evidence_id": "EV-1", "sha256_hash": "a" * 64}],
                        },
                    },
                }
            ]
        },
    )
    from backend import enterprise_api, governance_api

    monkeypatch.setattr(
        enterprise_api,
        "scope56",
        lambda *_: {
            "controls": [
                {
                    "control_id": "A.8.8",
                    "name": "Vulnerability management",
                    "conclusion": "Non-Compliant",
                    "human_review_current": False,
                    "human_review": None,
                    "review_token": "tok-1",
                    "latest_evaluation_id": 7,
                    "applicable": True,
                    "evidence": [{"evidence_id": "EV-1"}],
                }
            ]
        },
    )
    monkeypatch.setattr(governance_api, "listing", lambda *_: {"records": []})

    record_report_payload = {
        "protocol": "control-record-evidence-v2",
        "control_id": "A.8.8",
        "criteria": [
            {
                "criterion_id": "A.8.8:1",
                "description": "Kiểm tra vá",
                "observations": [{"evidence_id": "EV-1", "problematic_ids": ["PC-03"]}],
            }
        ],
    }
    ev_text = json.dumps(
        {
            "file": "hosts.csv",
            "source_locations": {
                "entries": [{"location": {"line_end": 4, "column": 2}, "value": "PC-03"}]
            },
        }
    )

    class FakeCur:
        def execute(self, sql, params=None):
            self._sql = sql

        def fetchone(self):
            return (1,)

        def fetchall(self):
            if "FROM evaluations" in self._sql:
                return [("A.8.8", [RECORD_TRACE + json.dumps(record_report_payload)])]
            if "FROM evidence" in self._sql:
                return [("EV-1", "hosts.csv", ev_text)]
            return []

    class FakeConn:
        def cursor(self):
            @contextmanager
            def _cm():
                yield FakeCur()

            return _cm()

    @contextmanager
    def fake_conn():
        yield FakeConn()

    monkeypatch.setattr(remediation_api, "get_connection", fake_conn)
    out = remediation_api.report(aid, user)
    assert out["records"][0]["problematic_ids"] == ["PC-03"]
    assert out["records"][0]["source_locations"][0]["location_label"] == "Dòng 4, Cột 2"
    assert out["control_details"][0]["control_id"] == "A.8.8"
