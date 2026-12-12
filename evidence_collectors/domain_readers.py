"""Deterministic domain-specific structured readers for operational exports.

Converts 5 structured operational export formats into `control-record-evidence-v1`
packets while preserving `source_locations`, `original_sha256`, `adapter_kind`,
and `provenance_verified=False`. Never fabricates missing fields or timestamps.
"""

from __future__ import annotations

import csv
import hashlib
import json
from io import StringIO
from typing import Any

PROTOCOL = "control-record-evidence-v1"
RULES_VERSION = "control-record-rules-v1"

ADAPTER_KINDS = (
    "git_repo_protection",
    "sast_sarif",
    "cicd_pipeline",
    "sla_uptime_incident",
    "hr_iam_export",
)


def _truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    return str(value or "").strip().lower() in {
        "true",
        "1",
        "yes",
        "y",
        "passed",
        "completed",
        "signed",
        "active",
        "enabled",
        "returned",
    }


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _clean_str_list(values: Any) -> list[str]:
    if not isinstance(values, list):
        return []
    seen: dict[str, None] = {}
    for item in values:
        text = str(item or "").strip()
        if text:
            seen.setdefault(text, None)
    return list(seen)


def _parse_number(value: Any) -> int | float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return value
    text = str(value).strip()
    if not text:
        return None
    try:
        num = float(text)
    except ValueError:
        return None
    return int(num) if num.is_integer() else num


def _unwrap_source_content(source: dict[str, Any]) -> tuple[str, dict[str, Any], str]:
    """Extract raw inner text, wrapper metadata, and original SHA-256."""
    raw = source.get("content", "")
    wrapper: dict[str, Any] = {}
    if isinstance(raw, str):
        raw_sha = str(source.get("sha256_hash") or hashlib.sha256(raw.encode("utf-8")).hexdigest())
        try:
            parsed = json.loads(raw)
        except ValueError:
            return raw, wrapper, raw_sha
        if isinstance(parsed, dict) and parsed.get("source_kind") in {
            "USER_PROVIDED_WEB_SOURCE",
            "READ_ONLY_SYSTEM_EXPORT",
        }:
            wrapper = parsed
            inner = parsed.get("content", "")
            inner_text = inner if isinstance(inner, str) else json.dumps(inner, ensure_ascii=False)
            sha = str(parsed.get("original_sha256") or raw_sha)
            return inner_text, wrapper, sha
        return raw, wrapper, raw_sha
    if isinstance(raw, dict):
        dumped = json.dumps(raw, ensure_ascii=False, sort_keys=True)
        sha = str(source.get("sha256_hash") or hashlib.sha256(dumped.encode("utf-8")).hexdigest())
        return dumped, wrapper, sha
    return "", wrapper, ""


def _base_envelope(
    *,
    control_id: str,
    assessment_id: str,
    adapter_kind: str,
    original_sha256: str,
    meta: dict[str, Any],
    wrapper: dict[str, Any],
    facts: dict[str, Any],
    policy: dict[str, Any],
    record_rows: list[dict[str, Any]],
    source_locations: list[dict[str, Any]],
) -> dict[str, Any]:
    target_id = str(meta.get("target_id") or wrapper.get("target_id") or "").strip()
    observed_at = str(meta.get("observed_at") or wrapper.get("observed_at") or "").strip()
    valid_until = str(meta.get("valid_until") or wrapper.get("valid_until") or "").strip()
    policy_version = str(meta.get("policy_version") or wrapper.get("policy_version") or "").strip()
    policy_scope = meta.get("policy_scope") or wrapper.get("policy_scope") or {}
    origin_reference = str(
        meta.get("origin_reference")
        or wrapper.get("origin")
        or wrapper.get("file")
        or f"domain-adapter://{adapter_kind}"
    ).strip()
    is_synthetic = meta.get("is_synthetic")
    if type(is_synthetic) is not bool:
        wrapper_synth = wrapper.get("is_synthetic")
        is_synthetic = wrapper_synth if type(wrapper_synth) is bool else False

    packet: dict[str, Any] = {
        "protocol": PROTOCOL,
        "rules_version": RULES_VERSION,
        "assessment_id": str(meta.get("assessment_id") or assessment_id),
        "control_id": control_id,
        "target_id": target_id,
        "observed_at": observed_at,
        "valid_until": valid_until,
        "policy_version": policy_version,
        "policy_scope": policy_scope,
        "origin_reference": origin_reference,
        "is_synthetic": is_synthetic,
        "provenance_verified": False,
        "adapter_kind": adapter_kind,
        "original_sha256": original_sha256,
        "source_locations": wrapper.get("source_locations") or {
            "reader_version": "domain-adapter-locations-v1",
            "original_sha256": original_sha256,
            "entries": source_locations,
        },
        "facts": facts,
        "policy": policy,
    }
    if record_rows:
        packet["record_rows"] = record_rows
    return packet


def _make_record_row(
    *,
    record_id: str,
    field: str,
    value: Any,
    meta: dict[str, Any],
    wrapper: dict[str, Any],
    adapter_kind: str,
    location: dict[str, Any],
    extra: dict[str, Any],
) -> dict[str, Any]:
    target_id = str(meta.get("target_id") or wrapper.get("target_id") or "").strip()
    observed_at = str(meta.get("observed_at") or wrapper.get("observed_at") or "").strip()
    origin_ref = str(
        meta.get("origin_reference") or wrapper.get("origin") or f"domain-adapter://{adapter_kind}"
    ).strip()
    recorded_by = str(meta.get("recorded_by") or f"adapter:{adapter_kind}").strip()
    return {
        "record_id": record_id,
        "field": field,
        "value": value,
        "target_id": target_id,
        "observed_at": observed_at,
        "origin_reference": origin_ref,
        "recorded_by": recorded_by,
        "source_location": location,
        **extra,
    }


def _parse_git_repo_protection(
    doc: dict[str, Any],
    *,
    control_id: str,
    assessment_id: str,
    original_sha256: str,
    wrapper: dict[str, Any],
) -> dict[str, Any] | None:
    if "repository" not in doc or not any(
        key in doc for key in ("branch_protection", "collaborators", "write_subjects")
    ):
        return None
    target_cid = control_id or "A.8.4"
    if target_cid != "A.8.4":
        return None

    repo = str(doc.get("repository") or "").strip()
    if not repo:
        return None

    write_subjects: list[str] = []
    if "write_subjects" in doc:
        write_subjects = _clean_str_list(doc.get("write_subjects"))
    elif isinstance(doc.get("collaborators"), list):
        for collab in doc["collaborators"]:
            if not isinstance(collab, dict):
                continue
            perm = str(collab.get("permission") or collab.get("role") or "").strip().lower()
            user_id = str(collab.get("username") or collab.get("id") or "").strip()
            if user_id and perm in {"write", "maintain", "admin", "push"}:
                write_subjects.append(user_id)
        write_subjects = _clean_str_list(write_subjects)

    approved = _clean_str_list(
        doc.get("approved_repository_writers")
        if "approved_repository_writers" in doc
        else doc.get("approved_writers")
    )
    bp = _as_dict(doc.get("branch_protection"))
    req_reviewers = _parse_number(
        bp.get("required_approving_review_count", doc.get("required_reviewers"))
    )
    policy_in = _as_dict(doc.get("policy"))
    min_reviewers = _parse_number(
        policy_in.get("policy_min_reviewers", doc.get("policy_min_reviewers"))
    )

    facts: dict[str, Any] = {}
    policy: dict[str, Any] = {}
    rows: list[dict[str, Any]] = []
    locs: list[dict[str, Any]] = []
    extra = {"asset_id": repo, "asset_type": "source_repository"}

    if write_subjects or "write_subjects" in doc or "collaborators" in doc:
        facts["repository_write_subjects"] = write_subjects
        loc = {"json_pointer": "/collaborators" if "collaborators" in doc else "/write_subjects"}
        locs.append({"location": loc, "value": ", ".join(write_subjects)})
        rows.append(
            _make_record_row(
                record_id=f"git:{repo}:write_subjects",
                field="repository_write_subjects",
                value=write_subjects,
                meta=doc,
                wrapper=wrapper,
                adapter_kind="git_repo_protection",
                location=loc,
                extra=extra,
            )
        )
    if "approved_repository_writers" in doc or "approved_writers" in doc:
        facts["approved_repository_writers"] = approved
        loc = {"json_pointer": "/approved_writers"}
        locs.append({"location": loc, "value": ", ".join(approved)})
        rows.append(
            _make_record_row(
                record_id=f"git:{repo}:approved_writers",
                field="approved_repository_writers",
                value=approved,
                meta=doc,
                wrapper=wrapper,
                adapter_kind="git_repo_protection",
                location=loc,
                extra=extra,
            )
        )
    if req_reviewers is not None:
        facts["required_reviewers"] = req_reviewers
        loc = {"json_pointer": "/branch_protection/required_approving_review_count"}
        locs.append({"location": loc, "value": req_reviewers})
        rows.append(
            _make_record_row(
                record_id=f"git:{repo}:required_reviewers",
                field="required_reviewers",
                value=req_reviewers,
                meta=doc,
                wrapper=wrapper,
                adapter_kind="git_repo_protection",
                location=loc,
                extra=extra,
            )
        )
    if min_reviewers is not None:
        policy["policy_min_reviewers"] = min_reviewers

    return _base_envelope(
        control_id=target_cid,
        assessment_id=assessment_id,
        adapter_kind="git_repo_protection",
        original_sha256=original_sha256,
        meta=doc,
        wrapper=wrapper,
        facts=facts,
        policy=policy,
        record_rows=rows,
        source_locations=locs,
    )


def _parse_sast_sarif(
    doc: dict[str, Any],
    *,
    control_id: str,
    assessment_id: str,
    original_sha256: str,
    wrapper: dict[str, Any],
) -> dict[str, Any] | None:
    is_sarif = isinstance(doc.get("runs"), list) and (
        str(doc.get("version") or "") == "2.1.0"
        or "sarif" in str(doc.get("$schema") or "").lower()
    )
    is_sast_json = isinstance(doc.get("findings"), list) and bool(
        doc.get("sast_tool") or doc.get("tool")
    )
    if not (is_sarif or is_sast_json):
        return None
    target_cid = control_id or "A.8.28"
    if target_cid != "A.8.28":
        return None

    meta_props = _as_dict(doc.get("properties"))
    merged_meta = {**meta_props, **doc}
    unresolved_critical = 0
    sast_commit = str(merged_meta.get("sast_commit") or merged_meta.get("commit_sha") or "").strip()
    asset_id = str(
        merged_meta.get("repository")
        or merged_meta.get("project")
        or merged_meta.get("asset_id")
        or "sast-target"
    ).strip()
    locs: list[dict[str, Any]] = []

    if is_sarif:
        for run_idx, run in enumerate(doc.get("runs") or []):
            if not isinstance(run, dict):
                continue
            vcp = run.get("versionControlProvenance") or []
            if not sast_commit and isinstance(vcp, list) and vcp and isinstance(vcp[0], dict):
                sast_commit = str(vcp[0].get("revisionId") or "").strip()
            for res_idx, result in enumerate(run.get("results") or []):
                if not isinstance(result, dict):
                    continue
                if result.get("suppressions"):
                    continue
                level = str(result.get("level") or "").strip().lower()
                sev = str((result.get("properties") or {}).get("severity") or "").strip().lower()
                if level == "error" or sev == "critical":
                    unresolved_critical += 1
                    locs.append(
                        {
                            "location": {"json_pointer": f"/runs/{run_idx}/results/{res_idx}"},
                            "value": str(result.get("ruleId") or level or sev),
                        }
                    )
        if not locs:
            locs.append(
                {"location": {"json_pointer": "/runs/0/results"}, "value": "0 critical findings"}
            )
    else:
        for idx, finding in enumerate(doc.get("findings") or []):
            if not isinstance(finding, dict):
                continue
            sev = str(finding.get("severity") or "").strip().lower()
            status = str(finding.get("status") or "open").strip().lower()
            if sev == "critical" and status not in {"resolved", "fixed", "false_positive"}:
                unresolved_critical += 1
                locs.append(
                    {
                        "location": {"json_pointer": f"/findings/{idx}"},
                        "value": str(finding.get("rule_id") or finding.get("id") or sev),
                    }
                )
        if not locs:
            locs.append({"location": {"json_pointer": "/findings"}, "value": "0 critical findings"})

    release_commit = str(merged_meta.get("release_commit") or "").strip()
    policy_in = _as_dict(merged_meta.get("policy"))
    max_critical = _parse_number(
        policy_in.get("max_critical_sast_findings", merged_meta.get("max_critical_sast_findings"))
    )

    facts: dict[str, Any] = {"unresolved_critical_sast_findings": unresolved_critical}
    policy: dict[str, Any] = {}
    extra = {"asset_id": asset_id, "asset_type": "code_repository"}
    rows = [
        _make_record_row(
            record_id=f"sast:{asset_id}:critical_count",
            field="unresolved_critical_sast_findings",
            value=unresolved_critical,
            meta=merged_meta,
            wrapper=wrapper,
            adapter_kind="sast_sarif",
            location=locs[0]["location"],
            extra=extra,
        )
    ]
    if sast_commit:
        facts["sast_commit"] = sast_commit
        rows.append(
            _make_record_row(
                record_id=f"sast:{asset_id}:sast_commit",
                field="sast_commit",
                value=sast_commit,
                meta=merged_meta,
                wrapper=wrapper,
                adapter_kind="sast_sarif",
                location={
                    "json_pointer": (
                        "/runs/0/versionControlProvenance/0/revisionId"
                        if is_sarif
                        else "/sast_commit"
                    )
                },
                extra=extra,
            )
        )
    if release_commit:
        facts["release_commit"] = release_commit
        rows.append(
            _make_record_row(
                record_id=f"sast:{asset_id}:release_commit",
                field="release_commit",
                value=release_commit,
                meta=merged_meta,
                wrapper=wrapper,
                adapter_kind="sast_sarif",
                location={"json_pointer": "/release_commit"},
                extra=extra,
            )
        )
    if max_critical is not None:
        policy["max_critical_sast_findings"] = max_critical

    return _base_envelope(
        control_id=target_cid,
        assessment_id=assessment_id,
        adapter_kind="sast_sarif",
        original_sha256=original_sha256,
        meta=merged_meta,
        wrapper=wrapper,
        facts=facts,
        policy=policy,
        record_rows=rows,
        source_locations=locs,
    )


def _parse_cicd_pipeline(
    doc: dict[str, Any],
    *,
    control_id: str,
    assessment_id: str,
    original_sha256: str,
    wrapper: dict[str, Any],
) -> dict[str, Any] | None:
    pipeline_id = str(doc.get("pipeline_id") or doc.get("workflow_run") or "").strip()
    if not pipeline_id or not any(k in doc for k in ("gates", "stages", "security_tests")):
        return None
    target_cid = control_id or ("A.8.29" if "security_tests" in doc else "A.8.25")
    if target_cid not in {"A.8.25", "A.8.29"}:
        return None

    extra = {"asset_id": pipeline_id, "asset_type": "cicd_pipeline"}
    facts: dict[str, Any] = {}
    rows: list[dict[str, Any]] = []
    locs: list[dict[str, Any]] = []

    if target_cid == "A.8.25":
        raw_gates = doc.get("gates") if isinstance(doc.get("gates"), list) else doc.get("stages")
        req_gates: list[str] = []
        passed_gates: list[str] = []
        if isinstance(raw_gates, list):
            for idx, gate in enumerate(raw_gates):
                if not isinstance(gate, dict):
                    continue
                gid = str(gate.get("id") or gate.get("name") or "").strip()
                if not gid:
                    continue
                status = str(gate.get("status") or "").strip().lower()
                if gate.get("required", True):
                    req_gates.append(gid)
                if status in {"passed", "success", "succeeded"}:
                    passed_gates.append(gid)
                locs.append(
                    {"location": {"json_pointer": f"/gates/{idx}"}, "value": f"{gid}:{status}"}
                )
        req_gates = _clean_str_list(doc.get("required_sdlc_gate_ids") or req_gates)
        passed_gates = _clean_str_list(passed_gates)
        facts["required_sdlc_gate_ids"] = req_gates
        facts["passed_sdlc_gate_ids"] = passed_gates
        rows.append(
            _make_record_row(
                record_id=f"cicd:{pipeline_id}:required_gates",
                field="required_sdlc_gate_ids",
                value=req_gates,
                meta=doc,
                wrapper=wrapper,
                adapter_kind="cicd_pipeline",
                location={"json_pointer": "/gates"},
                extra=extra,
            )
        )
        rows.append(
            _make_record_row(
                record_id=f"cicd:{pipeline_id}:passed_gates",
                field="passed_sdlc_gate_ids",
                value=passed_gates,
                meta=doc,
                wrapper=wrapper,
                adapter_kind="cicd_pipeline",
                location={"json_pointer": "/gates"},
                extra=extra,
            )
        )
        for commit_key in ("release_commit", "security_gate_commit"):
            commit_val = str(doc.get(commit_key) or "").strip()
            if commit_val:
                facts[commit_key] = commit_val
                rows.append(
                    _make_record_row(
                        record_id=f"cicd:{pipeline_id}:{commit_key}",
                        field=commit_key,
                        value=commit_val,
                        meta=doc,
                        wrapper=wrapper,
                        adapter_kind="cicd_pipeline",
                        location={"json_pointer": f"/{commit_key}"},
                        extra=extra,
                    )
                )
    else:
        raw_tests = _as_list(doc.get("security_tests"))
        req_tests: list[str] = []
        exec_tests: list[str] = []
        for idx, item in enumerate(raw_tests):
            if not isinstance(item, dict):
                continue
            tid = str(item.get("id") or item.get("name") or "").strip()
            if not tid:
                continue
            if item.get("required", True):
                req_tests.append(tid)
            if str(item.get("status") or "").strip().lower() in {"passed", "executed", "completed"}:
                exec_tests.append(tid)
            locs.append({"location": {"json_pointer": f"/security_tests/{idx}"}, "value": tid})
        facts["required_security_test_ids"] = _clean_str_list(req_tests)
        facts["executed_security_test_ids"] = _clean_str_list(exec_tests)
        for key in ("required_security_test_ids", "executed_security_test_ids"):
            rows.append(
                _make_record_row(
                    record_id=f"cicd:{pipeline_id}:{key}",
                    field=key,
                    value=facts[key],
                    meta=doc,
                    wrapper=wrapper,
                    adapter_kind="cicd_pipeline",
                    location={"json_pointer": "/security_tests"},
                    extra=extra,
                )
            )
        for sha_key in ("tested_build_sha256", "accepted_build_sha256"):
            sha_val = str(doc.get(sha_key) or "").strip()
            if sha_val:
                facts[sha_key] = sha_val
                rows.append(
                    _make_record_row(
                        record_id=f"cicd:{pipeline_id}:{sha_key}",
                        field=sha_key,
                        value=sha_val,
                        meta=doc,
                        wrapper=wrapper,
                        adapter_kind="cicd_pipeline",
                        location={"json_pointer": f"/{sha_key}"},
                        extra=extra,
                    )
                )

    return _base_envelope(
        control_id=target_cid,
        assessment_id=assessment_id,
        adapter_kind="cicd_pipeline",
        original_sha256=original_sha256,
        meta=doc,
        wrapper=wrapper,
        facts=facts,
        policy={},
        record_rows=rows,
        source_locations=locs,
    )


def _parse_sla_record(
    doc: dict[str, Any],
    *,
    control_id: str,
    assessment_id: str,
    original_sha256: str,
    wrapper: dict[str, Any],
    base_location: dict[str, Any],
) -> dict[str, Any] | None:
    service_id = str(doc.get("service_id") or "").strip()
    if not service_id or not any(
        k in doc
        for k in (
            "measured_service_recovery_seconds",
            "measured_recovery_seconds",
            "service_configuration_version",
        )
    ):
        return None
    is_a814 = "measured_recovery_seconds" in doc or "before_failover_data_sha256" in doc
    target_cid = control_id or ("A.8.14" if is_a814 else "A.8.21")
    if target_cid not in {"A.8.21", "A.8.14"}:
        return None

    policy_in = _as_dict(doc.get("policy"))
    facts: dict[str, Any] = {}
    policy: dict[str, Any] = {}
    rows: list[dict[str, Any]] = []
    locs: list[dict[str, Any]] = [{"location": base_location, "value": service_id}]

    if target_cid == "A.8.21":
        extra = {"asset_id": service_id, "asset_type": "network_service"}
        for key in ("service_configuration_version", "approved_service_configuration_version"):
            val = str(doc.get(key) or "").strip()
            if val:
                facts[key] = val
                rows.append(
                    _make_record_row(
                        record_id=f"sla:{service_id}:{key}",
                        field=key,
                        value=val,
                        meta=doc,
                        wrapper=wrapper,
                        adapter_kind="sla_uptime_incident",
                        location=base_location,
                        extra=extra,
                    )
                )
        measured = _parse_number(doc.get("measured_service_recovery_seconds"))
        if measured is not None:
            facts["measured_service_recovery_seconds"] = measured
            rows.append(
                _make_record_row(
                    record_id=f"sla:{service_id}:measured_recovery",
                    field="measured_service_recovery_seconds",
                    value=measured,
                    meta=doc,
                    wrapper=wrapper,
                    adapter_kind="sla_uptime_incident",
                    location=base_location,
                    extra=extra,
                )
            )
        contractual = _parse_number(
            policy_in.get("contractual_recovery_seconds", doc.get("contractual_recovery_seconds"))
        )
        if contractual is not None:
            policy["contractual_recovery_seconds"] = contractual
    else:
        extra = {"asset_id": service_id, "asset_type": "service"}
        measured = _parse_number(doc.get("measured_recovery_seconds"))
        if measured is not None:
            facts["measured_recovery_seconds"] = measured
            rows.append(
                _make_record_row(
                    record_id=f"sla:{service_id}:rto_measured",
                    field="measured_recovery_seconds",
                    value=measured,
                    meta=doc,
                    wrapper=wrapper,
                    adapter_kind="sla_uptime_incident",
                    location=base_location,
                    extra=extra,
                )
            )
        rto = _parse_number(policy_in.get("rto_seconds", doc.get("rto_seconds")))
        if rto is not None:
            policy["rto_seconds"] = rto
        for key in ("before_failover_data_sha256", "after_failover_data_sha256"):
            val = str(doc.get(key) or "").strip()
            if val:
                facts[key] = val
                rows.append(
                    _make_record_row(
                        record_id=f"sla:{service_id}:{key}",
                        field=key,
                        value=val,
                        meta=doc,
                        wrapper=wrapper,
                        adapter_kind="sla_uptime_incident",
                        location=base_location,
                        extra=extra,
                    )
                )

    return _base_envelope(
        control_id=target_cid,
        assessment_id=assessment_id,
        adapter_kind="sla_uptime_incident",
        original_sha256=original_sha256,
        meta=doc,
        wrapper=wrapper,
        facts=facts,
        policy=policy,
        record_rows=rows,
        source_locations=locs,
    )


def _parse_hr_iam_rows(
    items: list[tuple[dict[str, Any], dict[str, Any]]],
    *,
    meta: dict[str, Any],
    control_id: str,
    assessment_id: str,
    original_sha256: str,
    wrapper: dict[str, Any],
) -> dict[str, Any] | None:
    if not items:
        return None
    sample = items[0][0]
    if not any(k in sample for k in ("employee_id", "subject_id", "account_id", "party_id")):
        return None

    target_cid = control_id
    if not target_cid:
        if "mfa_enabled" in sample or "mfa_required" in sample:
            target_cid = "A.8.5"
        elif "training_completed" in sample:
            target_cid = "A.6.3"
        elif "nda_signed" in sample:
            target_cid = "A.6.6"
        elif "account_active" in sample or "laptop_returned" in sample:
            target_cid = "A.6.5"
    if target_cid not in {"A.6.3", "A.6.5", "A.6.6", "A.8.5"}:
        return None

    policy_in = _as_dict(meta.get("policy"))
    facts: dict[str, Any] = {}
    policy: dict[str, Any] = {}
    rows: list[dict[str, Any]] = []
    locs: list[dict[str, Any]] = []

    def subject_of(rec: dict[str, Any]) -> str:
        return str(
            rec.get("employee_id")
            or rec.get("subject_id")
            or rec.get("account_id")
            or rec.get("party_id")
            or ""
        ).strip()

    if target_cid == "A.6.3":
        if not any("training_completed" in rec for rec, _ in items):
            return None
        required_ids: list[str] = []
        completed_ids: list[str] = []
        scores: list[int | float] = []
        for idx, (rec, loc) in enumerate(items, 1):
            sid = subject_of(rec)
            if not sid:
                continue
            required_ids.append(sid)
            locs.append(
                {"location": loc, "value": f"{sid}:training={rec.get('training_completed')}"}
            )
            if _truthy(rec.get("training_completed")):
                completed_ids.append(sid)
            score = _parse_number(rec.get("retest_score"))
            if score is not None:
                scores.append(score)
        required_ids = _clean_str_list(required_ids)
        completed_ids = _clean_str_list(completed_ids)
        facts["required_learner_ids"] = required_ids
        facts["completed_learner_ids"] = completed_ids
        if scores:
            facts["retest_score"] = min(scores)
        min_score = _parse_number(
            policy_in.get(
                "training_min_score",
                meta.get("training_min_score", sample.get("training_min_score")),
            )
        )
        if min_score is not None:
            policy["training_min_score"] = min_score
        first_sid = required_ids[0] if required_ids else "HR-ROSTER"
        first_loc = items[0][1]
        for key in ("required_learner_ids", "completed_learner_ids"):
            rows.append(
                _make_record_row(
                    record_id=f"hr:a63:{key}",
                    field=key,
                    value=facts[key],
                    meta=meta,
                    wrapper=wrapper,
                    adapter_kind="hr_iam_export",
                    location=first_loc,
                    extra={"subject_id": first_sid},
                )
            )
        if "retest_score" in facts:
            rows.append(
                _make_record_row(
                    record_id="hr:a63:retest_score",
                    field="retest_score",
                    value=facts["retest_score"],
                    meta=meta,
                    wrapper=wrapper,
                    adapter_kind="hr_iam_export",
                    location=first_loc,
                    extra={"subject_id": first_sid},
                )
            )
    elif target_cid == "A.6.5":
        if not any("account_active" in rec or "laptop_returned" in rec for rec, _ in items):
            return None
        in_scope: list[str] = []
        remaining_active: list[str] = []
        approved_retention: list[str] = []
        req_assets: list[str] = []
        receipted_assets: list[str] = []
        for rec, loc in items:
            sid = subject_of(rec)
            if not sid:
                continue
            status = str(rec.get("employment_status") or "terminated").strip().lower()
            if status not in {"terminated", "offboarded", "resigned", "left"}:
                continue
            in_scope.append(sid)
            locs.append({"location": loc, "value": f"{sid}:active={rec.get('account_active')}"})
            if _truthy(rec.get("account_active")):
                remaining_active.append(sid)
            if _truthy(rec.get("approved_retention")):
                approved_retention.append(sid)
            asset = str(rec.get("assigned_asset_id") or "").strip()
            if asset:
                req_assets.append(asset)
                if _truthy(rec.get("laptop_returned")):
                    receipted_assets.append(asset)
        facts["in_scope_subject_ids"] = _clean_str_list(in_scope)
        facts["remaining_active_accounts"] = _clean_str_list(remaining_active)
        facts["approved_retention_accounts"] = _clean_str_list(approved_retention)
        facts["required_return_asset_ids"] = _clean_str_list(req_assets)
        facts["receipted_asset_ids"] = _clean_str_list(receipted_assets)
        first_sid = (
            facts["in_scope_subject_ids"][0]
            if facts["in_scope_subject_ids"]
            else "HR-OFFBOARD"
        )
        first_loc = items[0][1]
        for key, val in facts.items():
            rows.append(
                _make_record_row(
                    record_id=f"hr:a65:{key}",
                    field=key,
                    value=val,
                    meta=meta,
                    wrapper=wrapper,
                    adapter_kind="hr_iam_export",
                    location=first_loc,
                    extra={"subject_id": first_sid},
                )
            )
    elif target_cid == "A.6.6":
        if not any("nda_signed" in rec for rec, _ in items):
            return None
        parties: list[str] = []
        signatories: list[str] = []
        signed_vers: list[str] = []
        valid_vers = _clean_str_list(meta.get("valid_document_versions") or [])
        for rec, loc in items:
            sid = subject_of(rec)
            if not sid:
                continue
            parties.append(sid)
            locs.append({"location": loc, "value": f"{sid}:nda={rec.get('nda_signed')}"})
            if _truthy(rec.get("nda_signed")):
                signatories.append(sid)
            ver = str(rec.get("nda_version") or "").strip()
            if ver:
                signed_vers.append(ver)
            valid_v = str(rec.get("valid_nda_version") or "").strip()
            if valid_v:
                valid_vers.append(valid_v)
        facts["in_scope_parties"] = _clean_str_list(parties)
        facts["nda_signatories"] = _clean_str_list(signatories)
        facts["signed_document_versions"] = _clean_str_list(signed_vers)
        facts["valid_document_versions"] = _clean_str_list(valid_vers)
        first_sid = facts["in_scope_parties"][0] if facts["in_scope_parties"] else "HR-NDA"
        first_loc = items[0][1]
        for key, val in facts.items():
            rows.append(
                _make_record_row(
                    record_id=f"hr:a66:{key}",
                    field=key,
                    value=val,
                    meta=meta,
                    wrapper=wrapper,
                    adapter_kind="hr_iam_export",
                    location=first_loc,
                    extra={"subject_id": first_sid},
                )
            )
    else:  # A.8.5
        if not any("mfa_enabled" in rec for rec, _ in items):
            return None
        mfa_req: list[str] = []
        mfa_enf: list[str] = []
        pwd_lengths: list[int | float] = []
        for rec, loc in items:
            aid = subject_of(rec)
            if not aid:
                continue
            if rec.get("mfa_required", True) in (True, "true", "True", "1", "yes", 1):
                mfa_req.append(aid)
            if _truthy(rec.get("mfa_enabled")):
                mfa_enf.append(aid)
            locs.append({"location": loc, "value": f"{aid}:mfa={rec.get('mfa_enabled')}"})
            plen = _parse_number(rec.get("password_min_length"))
            if plen is not None:
                pwd_lengths.append(plen)
        facts["mfa_required_accounts"] = _clean_str_list(mfa_req)
        facts["mfa_enforced_accounts"] = _clean_str_list(mfa_enf)
        if pwd_lengths:
            facts["password_min_length"] = min(pwd_lengths)
        elif (top_plen := _parse_number(meta.get("password_min_length"))) is not None:
            facts["password_min_length"] = top_plen
        min_pwd = _parse_number(
            policy_in.get(
                "policy_password_min_length",
                meta.get(
                    "policy_password_min_length",
                    sample.get("policy_password_min_length"),
                ),
            )
        )
        if min_pwd is not None:
            policy["policy_password_min_length"] = min_pwd
        first_aid = (
            facts["mfa_required_accounts"][0]
            if facts["mfa_required_accounts"]
            else "iam-directory"
        )
        first_loc = items[0][1]
        for key, val in facts.items():
            rows.append(
                _make_record_row(
                    record_id=f"iam:a85:{key}",
                    field=key,
                    value=val,
                    meta=meta,
                    wrapper=wrapper,
                    adapter_kind="hr_iam_export",
                    location=first_loc,
                    extra={"asset_id": first_aid, "asset_type": "identity_account"},
                )
            )

    return _base_envelope(
        control_id=target_cid,
        assessment_id=assessment_id,
        adapter_kind="hr_iam_export",
        original_sha256=original_sha256,
        meta=meta,
        wrapper=wrapper,
        facts=facts,
        policy=policy,
        record_rows=rows,
        source_locations=locs,
    )


def _try_parse_csv(
    text: str,
    *,
    control_id: str,
    assessment_id: str,
    original_sha256: str,
    wrapper: dict[str, Any],
) -> dict[str, Any] | None:
    stripped = text.strip()
    if "\n" not in stripped or "," not in stripped.splitlines()[0]:
        return None
    try:
        reader = csv.DictReader(StringIO(stripped))
        fieldnames = [str(f).strip() for f in (reader.fieldnames or []) if f]
        if len(fieldnames) < 2:
            return None
        parsed_rows: list[tuple[dict[str, Any], dict[str, Any]]] = []
        for row_idx, row in enumerate(reader, start=2):
            if any(k is None for k in row):
                return None
            clean_row = {
                str(k).strip(): (v.strip() if isinstance(v, str) else v)
                for k, v in row.items()
            }
            parsed_rows.append((clean_row, {"line_end": row_idx, "column": 1}))
    except csv.Error:
        return None

    if not parsed_rows:
        return None
    first_row, first_loc = parsed_rows[0]
    if "service_id" in first_row and (
        "measured_service_recovery_seconds" in first_row or "measured_recovery_seconds" in first_row
    ):
        meta = dict(first_row)
        if "effective_at" in first_row and "expires_at" in first_row:
            meta["policy_scope"] = {
                "target_id": first_row.get("target_id", ""),
                "effective_at": first_row.get("effective_at", ""),
                "expires_at": first_row.get("expires_at", ""),
            }
        if "is_synthetic" in first_row:
            meta["is_synthetic"] = _truthy(first_row["is_synthetic"])
        return _parse_sla_record(
            meta,
            control_id=control_id,
            assessment_id=assessment_id,
            original_sha256=original_sha256,
            wrapper=wrapper,
            base_location=first_loc,
        )

    if any(k in first_row for k in ("employee_id", "subject_id", "account_id", "party_id")):
        meta = dict(first_row)
        if "effective_at" in first_row and "expires_at" in first_row:
            meta["policy_scope"] = {
                "target_id": first_row.get("target_id", ""),
                "effective_at": first_row.get("effective_at", ""),
                "expires_at": first_row.get("expires_at", ""),
            }
        if "is_synthetic" in first_row:
            meta["is_synthetic"] = _truthy(first_row["is_synthetic"])
        return _parse_hr_iam_rows(
            parsed_rows,
            meta=meta,
            control_id=control_id,
            assessment_id=assessment_id,
            original_sha256=original_sha256,
            wrapper=wrapper,
        )
    return None


def adapt_source_to_record_packet(
    source: dict[str, Any],
    *,
    control_id: str = "",
    assessment_id: str = "",
) -> dict[str, Any] | None:
    """Try converting a structured operational export into a control-record-evidence-v1 packet.

    Returns None for unrecognized or free-text sources (so they remain explicitly flagged
    in `uninterpreted_source_ids` rather than guessed).
    """
    inner_text, wrapper, original_sha256 = _unwrap_source_content(source)
    if not inner_text or not inner_text.strip():
        return None

    try:
        doc = json.loads(inner_text)
    except ValueError:
        doc = None

    if isinstance(doc, dict):
        if doc.get("protocol") == PROTOCOL:
            return doc
        for parser in (_parse_git_repo_protection, _parse_sast_sarif, _parse_cicd_pipeline):
            adapted = parser(
                doc,
                control_id=control_id,
                assessment_id=assessment_id,
                original_sha256=original_sha256,
                wrapper=wrapper,
            )
            if adapted is not None:
                return adapted
        sla_source = doc.get("sla_report") if isinstance(doc.get("sla_report"), dict) else doc
        if isinstance(sla_source, dict):
            merged_sla = {**doc, **sla_source}
            adapted_sla = _parse_sla_record(
                merged_sla,
                control_id=control_id,
                assessment_id=assessment_id,
                original_sha256=original_sha256,
                wrapper=wrapper,
                base_location={"json_pointer": "/sla_report" if "sla_report" in doc else "/"},
            )
            if adapted_sla is not None:
                return adapted_sla
        for list_key in ("hr_iam_records", "employees", "accounts", "records"):
            raw_list = doc.get(list_key)
            if isinstance(raw_list, list) and raw_list and isinstance(raw_list[0], dict):
                indexed = [
                    (item, {"json_pointer": f"/{list_key}/{idx}"})
                    for idx, item in enumerate(raw_list)
                    if isinstance(item, dict)
                ]
                adapted_hr = _parse_hr_iam_rows(
                    indexed,
                    meta=doc,
                    control_id=control_id,
                    assessment_id=assessment_id,
                    original_sha256=original_sha256,
                    wrapper=wrapper,
                )
                if adapted_hr is not None:
                    return adapted_hr
        return None

    return _try_parse_csv(
        inner_text,
        control_id=control_id,
        assessment_id=assessment_id,
        original_sha256=original_sha256,
        wrapper=wrapper,
    )
