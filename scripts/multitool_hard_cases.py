"""Offline replay adapted from Le Dang Khoa, KhoaTuan11 54f5902."""

from __future__ import annotations

import hashlib
import json
import os
import statistics
from pathlib import Path
from typing import Any

MAX_STEPS = 3
INITIAL_VERIFY_STEPS = 2
MODEL = "qwen2.5:7b"
LABELS = ("Compliant", "Non-Compliant", "Insufficient Evidence")
METHODS = ("FIXED_READERS", "REACT_ONE_PASS", "REACT_VERIFY_RECOLLECT")
FIXED_ORDER = ("read_asset_inventory", "read_policy_scope", "read_scan_history")
TOOL_DESCRIPTIONS = {
    "read_asset_inventory": "Đọc định danh, hệ điều hành và phạm vi tài sản tổng hợp.",
    "read_policy_scope": "Đọc chính sách nghiên cứu và điều kiện cần kiểm tra.",
    "read_scan_history": "Đọc hồ sơ quét lỗ hổng theo kỳ.",
    "read_patch_dossier": "Đọc hồ sơ đo trước, phê duyệt, thực hiện và đo lại bản vá.",
    "read_restore_receipt": "Đọc checksum, biên nhận sao lưu và kiểm tra khôi phục.",
}
REQUIRED_TOOLS = {
    "periodic_scan": ("read_asset_inventory", "read_policy_scope", "read_scan_history"),
    "patch_verification": ("read_asset_inventory", "read_policy_scope", "read_patch_dossier"),
    "restore_verification": ("read_asset_inventory", "read_policy_scope", "read_restore_receipt"),
}


def _source(case_id: str, tool: str, record: dict[str, Any]) -> dict[str, Any]:
    return {
        "tool": tool,
        "evidence_id": f"{case_id}-{tool.removeprefix('read_')}",
        "record": record,
    }


def build_dataset() -> tuple[list[dict[str, Any]], dict[str, str]]:
    """Return a frozen six-case input set and a separate evaluator-only oracle."""
    variants = [
        ("A.8.8", "HC01", "Quét theo lịch, đủ kỳ", "complete", "periodic_scan", "Compliant"),
        (
            "A.8.8",
            "HC02",
            "Quét theo lịch, một kỳ bị bỏ lỡ",
            "missed",
            "periodic_scan",
            "Non-Compliant",
        ),
        (
            "A.8.8",
            "HC03",
            "Bản vá được duyệt và đo lại đúng phiên bản",
            "patched",
            "patch_verification",
            "Compliant",
        ),
        (
            "A.8.8",
            "HC04",
            "Đo lại cho thấy bản vá chưa được áp dụng",
            "unpatched",
            "patch_verification",
            "Non-Compliant",
        ),
        (
            "A.8.13",
            "HC05",
            "Checksum và phép khôi phục khớp",
            "restored",
            "restore_verification",
            "Compliant",
        ),
        (
            "A.8.13",
            "HC06",
            "Checksum sau khôi phục không khớp",
            "mismatch",
            "restore_verification",
            "Non-Compliant",
        ),
    ]
    cases: list[dict[str, Any]] = []
    oracle: dict[str, str] = {}
    for control_id, case_id, title, variant, evidence_kind, expected in variants:
        required_tools = REQUIRED_TOOLS[evidence_kind]
        asset_id = f"SYNTH-{case_id}"
        scan_status = "missed" if variant == "missed" else "complete"
        patch_status = (
            "target version absent after recheck"
            if variant == "unpatched"
            else "target version present after recheck"
        )
        restore_status = (
            "checksum mismatch"
            if variant == "mismatch"
            else "checksum matched and restore read-back passed"
        )
        records = [
            _source(
                case_id,
                "read_asset_inventory",
                {
                    "assessment_id": case_id,
                    "asset_id": asset_id,
                    "scope": "isolated synthetic Debian VM",
                    "os_family": "Debian",
                },
            ),
            _source(
                case_id,
                "read_policy_scope",
                {
                    "assessment_id": case_id,
                    "control_id": control_id,
                    "scope": "isolated synthetic Debian VM",
                    "policy_version": "research-policy-v1",
                    "requirements": list(required_tools),
                },
            ),
            _source(
                case_id,
                "read_scan_history",
                {
                    "assessment_id": case_id,
                    "asset_id": asset_id,
                    "periods": ["2026-Q1", "2026-Q2"],
                    "status": scan_status,
                },
            ),
            _source(
                case_id,
                "read_patch_dossier",
                {
                    "assessment_id": case_id,
                    "asset_id": asset_id,
                    "before": "package version recorded",
                    "approval": "approval id recorded",
                    "execution": "receipt recorded",
                    "after": patch_status,
                },
            ),
            _source(
                case_id,
                "read_restore_receipt",
                {
                    "assessment_id": case_id,
                    "asset_id": asset_id,
                    "backup_id": f"BACKUP-{case_id}",
                    "verification": restore_status,
                },
            ),
        ]
        cases.append(
            {
                "case_id": case_id,
                "control_id": control_id,
                "assessment_id": case_id,
                "asset_id": asset_id,
                "objective": f"{title} trên {asset_id}",
                "public_required_evidence": list(required_tools),
                "sources": records,
                "scope": "Synthetic research scenario; not an ISO audit or endpoint measurement.",
            }
        )
        oracle[case_id] = expected
    return cases, oracle


def freeze(output: Path) -> tuple[list[dict[str, Any]], dict[str, str], str]:
    if output.exists():
        raise FileExistsError(f"Giữ nguyên thư mục cũ, chọn output mới: {output}")
    cases, oracle = build_dataset()
    output.mkdir(parents=True)
    raw = json.dumps(cases, ensure_ascii=False, indent=2).encode("utf-8")
    input_hash = hashlib.sha256(raw).hexdigest()
    (output / "locked-cases.json").write_bytes(raw)
    (output / "locked-cases.sha256").write_text(input_hash, encoding="ascii")
    (output / "oracle.json").write_text(json.dumps(oracle, indent=2), encoding="utf-8")
    manifest = {
        "protocol": "multitool-hard-cases-v2",
        "case_count": len(cases),
        "available_tools_per_case": len(TOOL_DESCRIPTIONS),
        "max_tool_reads": MAX_STEPS,
        "initial_reads_before_verify": INITIAL_VERIFY_STEPS,
        "methods": list(METHODS),
        "model": os.getenv("OLLAMA_MODEL", MODEL),
        "input_sha256": input_hash,
        "oracle_separate_from_model_input": True,
        "scope": "Synthetic frozen records; repeated runs are measurements, not independent cases.",
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return cases, oracle, input_hash


def _verify(
    case: dict[str, Any], collected: list[dict[str, Any]], proposed: dict[str, Any]
) -> dict[str, Any]:
    observed_tools = {row["tool"] for row in collected}
    missing = [tool for tool in case["public_required_evidence"] if tool not in observed_tools]
    ids = {row["evidence_id"] for row in collected}
    invalid_citations = [item for item in proposed["citations"] if item not in ids]
    blocked = bool(missing or invalid_citations or not proposed["citations"])
    return {
        "accepted": not blocked,
        "final_label": proposed["label"] if not blocked else "Insufficient Evidence",
        "missing_tools": missing,
        "invalid_citations": invalid_citations,
        "reason": "missing_required_evidence"
        if missing
        else "invalid_or_empty_citations"
        if blocked
        else "evidence_complete",
    }


def summarize(rows: list[dict[str, Any]], oracle: dict[str, str], repeats: int) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    for method in METHODS:
        group = [row for row in rows if row["method"] == method]
        accuracy_by_repeat = [
            sum(
                row["final_label"] == oracle[row["case_id"]]
                for row in group
                if row["repeat"] == repeat
            )
            / len(oracle)
            for repeat in range(1, repeats + 1)
        ]
        latencies = [row["seconds"] for row in group]
        summary[method] = {
            "runs": len(group),
            "accuracy_by_repeat": accuracy_by_repeat,
            "accuracy_mean": statistics.mean(accuracy_by_repeat),
            "accuracy_stdev": statistics.stdev(accuracy_by_repeat)
            if len(accuracy_by_repeat) > 1
            else None,
            "latency_mean_seconds": statistics.mean(latencies),
            "latency_stdev_seconds": statistics.stdev(latencies) if len(latencies) > 1 else None,
            "latency_median_seconds": statistics.median(latencies),
            "mean_tool_reads": statistics.mean(row["tool_reads"] for row in group),
            "verify_triggers": sum(
                any(
                    e["event"] == "VERIFY" and e.get("phase") == "initial" and not e["accepted"]
                    for e in row["trace"]
                )
                for row in group
            ),
            "reconsider_started": sum(
                any(e["event"] == "REACT_RECONSIDER" for e in row["trace"]) for row in group
            ),
            "reconsider_collected": sum(
                any(e["event"] == "COLLECT" and e["phase"] == "reconsider" for e in row["trace"])
                for row in group
            ),
            "matched": sum(row["final_label"] == oracle[row["case_id"]] for row in group),
            "denominator": len(group),
        }
    return summary


def replay(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Recheck the original trace protocol without running a model."""
    cases, oracle = build_dataset()
    pending = {(key, method, r) for key in oracle for method in METHODS for r in (1, 2, 3)}
    by_id = {case["case_id"]: case for case in cases}
    for row in rows:
        key = row["case_id"], row["method"], row["repeat"]
        if key not in pending:
            raise ValueError(f"Unexpected or duplicate run: {key}")
        pending.remove(key)
        case = by_id[key[0]]
        sources = {s["tool"]: s for s in case["sources"]}
        collected: list[dict[str, Any]] = []
        proposal = verified = None
        for event in row["trace"]:
            if event["event"] == "COLLECT":
                source = sources[event["tool"]]
                if event["evidence_id"] != source["evidence_id"] or len(collected) >= MAX_STEPS:
                    raise ValueError(f"Invalid read: {key}")
                collected.append(source)
                proposal = verified = None
            elif event["event"] == "EVALUATE":
                proposal = event
                verified = None
            elif event["event"] == "VERIFY":
                if not proposal or proposal["label"] not in LABELS:
                    raise ValueError(f"Missing evaluation: {key}")
                verified = _verify(case, collected, proposal)
                if any(event[k] != v for k, v in verified.items()):
                    raise ValueError(f"Verification mismatch: {key}")
        if (
            not verified
            or verified != row["final_verification"]
            or row["final_label"] != verified["final_label"]
            or row["tool_reads"] != len(collected)
            or row["read_tools"] != [s["tool"] for s in collected]
            or row["match"] != (row["final_label"] == oracle[key[0]])
        ):
            raise ValueError(f"Inconsistent result: {key}")
    if pending:
        raise ValueError("Incomplete run matrix")
    return summarize(rows, oracle, 3)


def main() -> None:
    import subprocess

    root = Path(__file__).resolve().parents[1]
    prefix = "54f590289f869581359562b91ba79da13d1f3f04:docs/a8-validation-artifacts/"

    def artifact(path: str, digest: str) -> bytes:
        raw = subprocess.check_output(["git", "show", prefix + path], cwd=root)
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(path)
        return raw

    artifact(
        "lynis/lynis-report.dat", "8113fe8b8e0a9211e129a0ae37751dcb9363de8fefb5fb647aea05da0a2d4a93"
    )
    artifact("lynis/lynis.log", "20a39e5df86f1d2b8426e83faef9af1a5fd522f3e2f44f87d47856ebf34c4460")
    folder = "react-hard/run-003/"
    cases, oracle = build_dataset()
    for filename, data in [("locked-cases.json", cases), ("oracle.json", oracle)]:
        raw = json.dumps(data, ensure_ascii=False, indent=2).encode()
        artifact(folder + filename, hashlib.sha256(raw).hexdigest())
    rows = artifact(
        folder + "raw-results.json",
        "50dc1cebfe68249b409f01a33d7856e3c6d84ebfc1794d1494d7b625134cc4a3",
    )
    print(json.dumps(replay(json.loads(rows)), indent=2))


if __name__ == "__main__":
    main()
