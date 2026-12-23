"""Disjoint stored readers derived from structure, never filenames or answers."""

import json


def structure(source):
    """Return a small structural description without employee answers or PII."""
    raw = source.get("content", source.get("extracted_text", ""))
    try:
        wrapper = json.loads(raw) if isinstance(raw, str) else raw
        if not isinstance(wrapper, dict):
            return {}, set()
        content = wrapper.get("content")
        document = (
            json.loads(content)
            if isinstance(content, str) and content.lstrip().startswith("{")
            else wrapper
        )
        if not isinstance(document, dict):
            document = {}
        from evidence_collectors.table_mapping import read_rows

        try:
            rows = read_rows(wrapper) if wrapper.get("source_locations") else []
        except (ValueError, TypeError, KeyError):
            # A nested JSON measurement is not a flat table; retain its envelope.
            rows = []
        columns = set().union(*(set(row) for row, _ in rows)) if rows else set()
        return document, columns
    except (ValueError, TypeError, KeyError, AttributeError):
        return {}, set()


def structured_tool(source):
    document, columns = structure(source)
    # JSON exports may expose asset_id columns too. Their role is an observed
    # measurement, not a roster; inspect the explicit export envelope first.
    if document.get("export_version") and isinstance(document.get("records"), list):
        return "read_probe_receipts"
    # Records of an event/result differ from a policy or roster. A single file
    # is routed once; mixed/unknown formats keep the legacy reader below.
    if {"employee_id", "question_id", "answer"} <= columns or {
        "status",
        "completed_at",
        "score",
    } <= columns:
        return "read_probe_receipts"
    if {"employee_id", "system_id", "period"} <= columns:
        return "read_inventory"
    if {"asset_id", "system_id", "period"} <= columns:
        return "read_inventory"
    schema = document.get("evidence_schema", "")
    if isinstance(schema, str) and (
        "-policy-v" in schema or schema == "awareness-test-register-v1"
    ):
        return "read_configuration"
    if str(document.get("schema", "")).startswith(
        ("a813-backup-receipt-", "a813-restore-receipt-")
    ):
        return "read_probe_receipts"
    return None


def observed_summary(source):
    document, columns = structure(source)
    # Explicit allowlist: no instructions, answers, oracle or unbounded snippets.
    facts = {
        key: document[key]
        for key in (
            "evidence_schema",
            "system_id",
            "period",
            "effective_at",
            "expires_at",
            "measured_at",
            "finished_at",
            "version",
            "status",
            "result",
        )
        if isinstance(document.get(key), (str, int, float, bool))
    }
    from agent_core.react_trace import sanitize_evidence_text

    return dict(
        evidence_id=source["evidence_id"],
        columns=[sanitize_evidence_text(c)[0][:64] for c in sorted(columns)[:32]],
        facts={key: sanitize_evidence_text(str(value))[0][:100] for key, value in facts.items()},
    )
