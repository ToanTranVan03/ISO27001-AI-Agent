"""Wave 2 unit tests: PDF encryption/OCR, domain readers, A.8 record_rows, and export collectors."""

from __future__ import annotations

import json
from copy import deepcopy
from datetime import UTC, datetime
from io import BytesIO
from uuid import UUID

import pytest
from pypdf import PdfWriter

from agent_core.control_matrix import VERSION, evaluate, profiles
from evidence_collectors import (
    document_parser,
    domain_readers,
    located_reader,
    source_intake,
)
from evidence_collectors import (
    structured_export_collectors as sec,
)

NOW = datetime(2026, 12, 12, tzinfo=UTC)
AID = str(UUID(int=77))


def _make_blank_pdf_bytes(*, encrypted: bool = False) -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    if encrypted:
        writer.encrypt("top-secret-password")
    buf = BytesIO()
    writer.write(buf)
    return buf.getvalue()


def _common_meta(**extra):
    base = {
        "assessment_id": AID,
        "target_id": "corp-prod-01",
        "observed_at": "2026-12-11T00:00:00+00:00",
        "valid_until": "2026-12-13T00:00:00+00:00",
        "policy_version": "policy-2026-v1",
        "policy_scope": {
            "target_id": "corp-prod-01",
            "effective_at": "2026-12-01T00:00:00+00:00",
            "expires_at": "2027-01-01T00:00:00+00:00",
        },
        "origin_reference": "Exported operational artifact (test)",
        "is_synthetic": True,
    }
    base.update(extra)
    return base


def test_encrypted_pdf_returns_structured_error_without_crash():
    raw = _make_blank_pdf_bytes(encrypted=True)

    with pytest.raises(document_parser.DocumentParseError) as parser_exc:
        document_parser.extract_document_text("secret.pdf", raw)
    assert parser_exc.value.error_code == document_parser.PDF_ENCRYPTED_ERROR_CODE
    assert "PDF_ENCRYPTED_PASSWORD_REQUIRED" in str(parser_exc.value)

    with pytest.raises(document_parser.DocumentParseError) as loc_exc:
        located_reader.read_locations("secret.pdf", raw)
    assert loc_exc.value.error_code == document_parser.PDF_ENCRYPTED_ERROR_CODE

    a61_type = next(
        c for c in source_intake.controls() if c["control_id"] == "A.6.1"
    )["expected_evidence_types"][0]
    with pytest.raises(document_parser.DocumentParseError) as intake_exc:
        source_intake.prepare(
            assessment_id=AID,
            control_id="A.6.1",
            filename="secret.pdf",
            raw=raw,
            evidence_type=a61_type,
            origin="HR encrypted export",
            observed_at="2026-12-11T08:00:00+07:00",
        )
    assert intake_exc.value.error_code == document_parser.PDF_ENCRYPTED_ERROR_CODE


def test_scanned_pdf_flags_needs_ocr_engine_and_supports_offline_ocr_branch(monkeypatch):
    raw = _make_blank_pdf_bytes(encrypted=False)
    monkeypatch.setattr(document_parser, "_available_local_ocr_engine", lambda: None)

    diag = document_parser.inspect_pdf_document(raw, run_ocr=True)
    assert diag["scanned_or_low_text"] is True
    assert diag["ocr_used"] is False
    assert diag["ocr_status"] == "NEEDS_OCR_ENGINE"

    with pytest.raises(document_parser.DocumentParseError) as parser_exc:
        document_parser.extract_document_text("scan.pdf", raw)
    assert parser_exc.value.error_code == "NEEDS_OCR_ENGINE"
    assert parser_exc.value.details["ocr_status"] == "NEEDS_OCR_ENGINE"

    loc_result = located_reader.read_locations("scan.pdf", raw)
    assert loc_result["pdf_diagnostics"]["ocr_status"] == "NEEDS_OCR_ENGINE"
    assert loc_result["pdf_diagnostics"]["scanned_or_low_text"] is True

    a61_type = next(
        c for c in source_intake.controls() if c["control_id"] == "A.6.1"
    )["expected_evidence_types"][0]
    with pytest.raises(document_parser.DocumentParseError) as intake_exc:
        source_intake.prepare(
            assessment_id=AID,
            control_id="A.6.1",
            filename="scan.pdf",
            raw=raw,
            evidence_type=a61_type,
            origin="Scanned HR PDF export",
            observed_at="2026-12-11T08:00:00+07:00",
        )
    assert intake_exc.value.error_code == "NEEDS_OCR_ENGINE"

    ocr_sample = "Biên bản sàng lọc nhân sự đã được phòng Nhân sự đối chiếu đầy đủ ngày 11/12/2026."
    monkeypatch.setattr(
        document_parser,
        "_run_local_ocr",
        lambda content: (ocr_sample, "rapidocr_onnxruntime"),
    )
    extracted = document_parser.extract_document_text("scan.pdf", raw)
    assert extracted == ocr_sample

    prepared = source_intake.prepare(
        assessment_id=AID,
        control_id="A.6.1",
        filename="scan.pdf",
        raw=raw,
        evidence_type=a61_type,
        origin="Scanned HR PDF export",
        observed_at="2026-12-11T08:00:00+07:00",
    )
    payload = json.loads(prepared["extracted_text"])
    assert payload["ocr_used"] is True
    assert payload["ocr_status"] == "OCR_APPLIED"
    assert payload["ocr_engine"] == "rapidocr_onnxruntime"


def test_five_domain_readers_adapt_into_control_matrix_without_uninterpreted():
    # 1. Git / Repository protection JSON (A.8.4)
    git_doc = {
        **_common_meta(),
        "repository": "iso-core-api",
        "collaborators": [
            {"username": "dev-alice", "permission": "write"},
            {"username": "rogue-dev", "permission": "admin"},
            {"username": "viewer-bob", "permission": "read"},
        ],
        "approved_writers": ["dev-alice"],
        "branch_protection": {"required_approving_review_count": 2},
        "policy_min_reviewers": 2,
    }
    git_eval = evaluate(
        "A.8.4",
        [{"evidence_id": "EV-GIT", "content": json.dumps(git_doc)}],
        AID,
        now=NOW,
    )
    assert git_eval is not None
    assert git_eval["uninterpreted_source_ids"] == []
    assert git_eval["conclusion"] == "Partially Compliant"
    assert git_eval["criteria"][0]["observations"][0]["problematic_ids"] == ["rogue-dev"]
    assert git_eval["source_bindings"][0]["adapter_kind"] == "git_repo_protection"
    assert git_eval["source_bindings"][0]["provenance_verified"] is False

    # 2. SAST SARIF 2.1.0 JSON (A.8.28)
    sarif_doc = {
        **_common_meta(),
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "repository": "iso-core-api",
        "release_commit": "abc1234",
        "max_critical_sast_findings": 0,
        "runs": [
            {
                "versionControlProvenance": [{"revisionId": "abc1234"}],
                "results": [
                    {"ruleId": "SQLI-01", "level": "error"},
                    {"ruleId": "INFO-02", "level": "note"},
                ],
            }
        ],
    }
    sast_eval = evaluate(
        "A.8.28",
        [{"evidence_id": "EV-SARIF", "content": json.dumps(sarif_doc)}],
        AID,
        now=NOW,
    )
    assert sast_eval is not None
    assert sast_eval["uninterpreted_source_ids"] == []
    assert sast_eval["conclusion"] == "Partially Compliant"
    assert sast_eval["criteria"][0]["conclusion"] == "Non-Compliant"
    assert sast_eval["criteria"][1]["conclusion"] == "Compliant"
    assert sast_eval["source_bindings"][0]["adapter_kind"] == "sast_sarif"

    # 3. CI/CD pipeline report JSON (A.8.25)
    cicd_doc = {
        **_common_meta(),
        "pipeline_id": "gh-run-901",
        "release_commit": "def5678",
        "security_gate_commit": "def5678",
        "gates": [
            {"id": "sast", "required": True, "status": "passed"},
            {"id": "dast", "required": True, "status": "failed"},
        ],
    }
    cicd_eval = evaluate(
        "A.8.25",
        [{"evidence_id": "EV-CICD", "content": json.dumps(cicd_doc)}],
        AID,
        now=NOW,
    )
    assert cicd_eval is not None
    assert cicd_eval["uninterpreted_source_ids"] == []
    assert cicd_eval["criteria"][0]["observations"][0]["problematic_ids"] == ["dast"]
    assert cicd_eval["source_bindings"][0]["adapter_kind"] == "cicd_pipeline"

    # 4. SLA uptime/incident CSV (A.8.21)
    sla_csv = "\n".join(
        [
            "service_id,service_configuration_version,approved_service_configuration_version,"
            "measured_service_recovery_seconds,contractual_recovery_seconds,target_id,"
            "observed_at,valid_until,policy_version,effective_at,expires_at,is_synthetic",
            "gw-edge-01,v2.4,v2.4,120,300,corp-prod-01,2026-12-11T00:00:00+00:00,"
            "2026-12-13T00:00:00+00:00,policy-2026-v1,2026-12-01T00:00:00+00:00,"
            "2027-01-01T00:00:00+00:00,true",
        ]
    )
    sla_eval = evaluate(
        "A.8.21",
        [{"evidence_id": "EV-SLA", "content": sla_csv}],
        AID,
        now=NOW,
    )
    assert sla_eval is not None
    assert sla_eval["uninterpreted_source_ids"] == []
    assert sla_eval["conclusion"] == "Compliant"
    assert sla_eval["source_bindings"][0]["adapter_kind"] == "sla_uptime_incident"

    # 5. HR / IAM export CSV (A.6.3 training & A.8.5 MFA)
    hr_csv = "\n".join(
        [
            "employee_id,training_completed,retest_score,training_min_score,target_id,"
            "observed_at,valid_until,policy_version,effective_at,expires_at,is_synthetic",
            "NV001,true,90,80,corp-prod-01,2026-12-11T00:00:00+00:00,2026-12-13T00:00:00+00:00,"
            "policy-2026-v1,2026-12-01T00:00:00+00:00,2027-01-01T00:00:00+00:00,true",
            "NV002,false,85,80,corp-prod-01,2026-12-11T00:00:00+00:00,2026-12-13T00:00:00+00:00,"
            "policy-2026-v1,2026-12-01T00:00:00+00:00,2027-01-01T00:00:00+00:00,true",
        ]
    )
    hr_eval = evaluate("A.6.3", [{"evidence_id": "EV-HR", "content": hr_csv}], AID, now=NOW)
    assert hr_eval is not None
    assert hr_eval["uninterpreted_source_ids"] == []
    assert hr_eval["criteria"][0]["observations"][0]["problematic_ids"] == ["NV002"]
    assert hr_eval["source_bindings"][0]["adapter_kind"] == "hr_iam_export"

    iam_json = {
        **_common_meta(),
        "policy_password_min_length": 12,
        "accounts": [
            {
                "account_id": "acc-01",
                "mfa_required": True,
                "mfa_enabled": True,
                "password_min_length": 14,
            },
            {
                "account_id": "acc-02",
                "mfa_required": True,
                "mfa_enabled": False,
                "password_min_length": 14,
            },
        ],
    }
    iam_eval = evaluate(
        "A.8.5",
        [{"evidence_id": "EV-IAM", "content": json.dumps(iam_json)}],
        AID,
        now=NOW,
    )
    assert iam_eval is not None
    assert iam_eval["uninterpreted_source_ids"] == []
    assert iam_eval["criteria"][0]["observations"][0]["problematic_ids"] == ["acc-02"]
    assert iam_eval["source_bindings"][0]["adapter_kind"] == "hr_iam_export"

    # Unstructured free text must still NOT be adapted by domain readers
    assert domain_readers.adapt_source_to_record_packet(
        {"evidence_id": "FREE-1", "content": "Unstructured operational note without schema."},
        control_id="A.8.4",
        assessment_id=AID,
    ) is None


def test_a8_record_rows_constraints_and_backwards_compatibility():
    all_profiles = profiles()
    a8_controls = [cid for cid in all_profiles if cid.startswith("A.8.")]
    assert len(a8_controls) == 34
    for cid in a8_controls:
        schema = all_profiles[cid].get("record_row_schema")
        assert isinstance(schema, dict)
        assert "asset_id" in schema["required_fields"]
        assert "asset_type" in schema["required_fields"]
        assert len(schema["allowed_asset_types"]) >= 1

    base_packet = {
        "protocol": "control-record-evidence-v1",
        "rules_version": VERSION,
        **_common_meta(),
        "control_id": "A.8.8",
        "facts": {
            "required_scan_period_ids": ["2026-W50"],
            "completed_scan_period_ids": ["2026-W50"],
            "required_patch_ids": ["PATCH-01"],
            "verified_installed_patch_ids": ["PATCH-01"],
        },
        "policy": {},
    }

    # Backwards-compatible: facts-only without record_rows still passes
    res_facts_only = evaluate(
        "A.8.8",
        [{"evidence_id": "S1", "content": json.dumps(base_packet)}],
        AID,
        now=NOW,
    )
    assert res_facts_only is not None and res_facts_only["conclusion"] == "Compliant"

    # Explicit require_record_rows=True without record_rows fails closed
    req_rows_packet = {**base_packet, "require_record_rows": True}
    res_req = evaluate(
        "A.8.8",
        [{"evidence_id": "S2", "content": json.dumps(req_rows_packet)}],
        AID,
        now=NOW,
    )
    assert res_req is not None and res_req["conclusion"] == "Insufficient Evidence"

    # Valid A.8.8 record_rows with asset_id + valid asset_type passes
    with_rows = deepcopy(base_packet)
    with_rows["record_rows"] = [
        {
            "record_id": f"r-{key}",
            "field": key,
            "value": val,
            "target_id": with_rows["target_id"],
            "observed_at": with_rows["observed_at"],
            "origin_reference": with_rows["origin_reference"],
            "recorded_by": "ops-scanner",
            "asset_id": "SRV-APP-01",
            "asset_type": "server",
        }
        for key, val in with_rows["facts"].items()
    ]
    res_valid = evaluate(
        "A.8.8",
        [{"evidence_id": "S3", "content": json.dumps(with_rows)}],
        AID,
        now=NOW,
    )
    assert res_valid is not None and res_valid["conclusion"] == "Compliant"

    # Missing asset_id must fail closed to Insufficient Evidence
    missing_asset = deepcopy(with_rows)
    missing_asset["record_rows"][0].pop("asset_id")
    res_missing = evaluate(
        "A.8.8",
        [{"evidence_id": "S4", "content": json.dumps(missing_asset)}],
        AID,
        now=NOW,
    )
    assert res_missing is not None and res_missing["conclusion"] == "Insufficient Evidence"

    # Wrong asset_type outside endpoint_host family must fail closed
    wrong_type = deepcopy(with_rows)
    wrong_type["record_rows"][0]["asset_type"] = "network_zone"
    res_wrong = evaluate(
        "A.8.8",
        [{"evidence_id": "S5", "content": json.dumps(wrong_type)}],
        AID,
        now=NOW,
    )
    assert res_wrong is not None and res_wrong["conclusion"] == "Insufficient Evidence"


def test_structured_export_collectors_tier_separation_and_read_only_collection(tmp_path):
    manifest = sec.coverage_manifest()
    counts = manifest["counts"]
    assert counts["live_container_probe"] == 18
    assert counts["a6_structured_export"] == 8
    assert counts["a7_structured_export"] == 14
    assert counts["a8_structured_export"] == 16
    assert counts["structured_export_collector"] == 38
    assert counts["total_56"] == 56
    assert sec.LIVE_CONTAINER_PROBE_CONTROLS.isdisjoint(sec.structured_export_controls())

    assert sec.get_control_collection_tier("A.8.8") == "LIVE_CONTAINER_PROBE"
    assert sec.get_control_collection_tier("A.8.4") == "READ_ONLY_SYSTEM_EXPORT_COLLECTOR"
    assert sec.get_control_collection_tier("A.6.3") == "READ_ONLY_SYSTEM_EXPORT_COLLECTOR"
    assert sec.get_control_collection_tier("A.7.2") == "READ_ONLY_SYSTEM_EXPORT_COLLECTOR"

    # Build read-only exports across A.6.3, A.7.2, A.8.4
    (tmp_path / "A.8.4").mkdir()
    git_file = tmp_path / "A.8.4" / "branch-protection.json"
    git_file.write_text(
        json.dumps(
            {
                **_common_meta(),
                "repository": "payments-svc",
                "write_subjects": ["dev-1"],
                "approved_writers": ["dev-1"],
                "branch_protection": {"required_approving_review_count": 2},
                "policy_min_reviewers": 2,
            }
        ),
        encoding="utf-8",
    )

    (tmp_path / "A.6.3").mkdir()
    hr_file = tmp_path / "A.6.3" / "training.csv"
    hr_file.write_text(
        "employee_id,training_completed,retest_score,training_min_score,target_id,"
        "observed_at,valid_until,policy_version,effective_at,expires_at,is_synthetic\n"
        "NV001,true,95,80,corp-prod-01,2026-12-11T00:00:00+00:00,2026-12-13T00:00:00+00:00,"
        "policy-2026-v1,2026-12-01T00:00:00+00:00,2027-01-01T00:00:00+00:00,true\n",
        encoding="utf-8",
    )

    # Attempting to collect a LIVE_CONTAINER_PROBE control without explicit opt-in is blocked
    live_file = tmp_path / "sample.json"
    live_file.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="LIVE_CONTAINER_PROBE"):
        sec.collect_structured_export("A.8.8", live_file, assessment_id=AID, allowed_root=tmp_path)

    # Path traversal outside allowed_root is blocked
    with pytest.raises(ValueError, match="vượt ra ngoài"):
        sec.collect_structured_export(
            "A.8.4",
            git_file,
            assessment_id=AID,
            allowed_root=tmp_path / "A.6.3",
        )

    batch = sec.collect_directory_exports(tmp_path, assessment_id=AID)
    assert batch["access_mode"] == "READ_ONLY"
    assert batch["collection_tier"] == "READ_ONLY_SYSTEM_EXPORT_COLLECTOR"
    assert batch["live_container_probe"] is False
    assert batch["collected_count"] == 2
    assert batch["errors"] == []

    by_cid = {item["control_id"]: item for item in batch["items"]}
    assert by_cid["A.8.4"]["collection_tier"] == "READ_ONLY_SYSTEM_EXPORT_COLLECTOR"
    assert by_cid["A.8.4"]["live_container_probe"] is False
    assert len(by_cid["A.8.4"]["sha256_hash"]) == 64
    assert by_cid["A.8.4"]["adapter_kind"] == "git_repo_protection"

    # End-to-end check: collected item evaluates cleanly in control_matrix
    eval_a84 = evaluate("A.8.4", [by_cid["A.8.4"]], AID, now=NOW)
    assert eval_a84 is not None and eval_a84["conclusion"] == "Compliant"
    eval_a63 = evaluate("A.6.3", [by_cid["A.6.3"]], AID, now=NOW)
    assert eval_a63 is not None and eval_a63["conclusion"] == "Compliant"
