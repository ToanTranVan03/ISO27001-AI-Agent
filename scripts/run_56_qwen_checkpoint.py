"""Resumable real-Ollama (`qwen2.5:7b`) 56-control ReAct checkpoint runner.

Runs the real LangGraph ReAct tool-selection loop (`REACT_DECIDE -> REACT_OBSERVE
-> EVALUATE -> VERIFY -> REPORT`) against local Ollama using unified `OLLAMA_NUM_CTX`
from `agent_core.runtime_config` on an isolated synthetic trial store (never writes to
production/main PostgreSQL tables). Saves atomic JSON checkpoints after every control
so full 56/56 batches can be paused and resumed cleanly via `--resume`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from contextlib import contextmanager
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent_core import graph_builder, runtime_config  # noqa: E402
from agent_core.control_matrix import VERSION as MATRIX_VERSION  # noqa: E402
from agent_core.control_matrix import profiles as matrix_profiles  # noqa: E402
from agent_core.react_trace import summarize_execution_trace  # noqa: E402
from backend import database  # noqa: E402

CHECKPOINT_PROTOCOL = "qwen56-checkpoint-v1"
REAL_SELECTION_MODE = "REAL_OLLAMA_QWEN25_7B"
ISOLATED_ASSESSMENT_ID = "00000000-0000-0000-0000-000000000056"


def sorted_56_controls() -> list[str]:
    """Return all 56 catalog control IDs in natural Annex A order."""
    return sorted(
        matrix_profiles().keys(),
        key=lambda cid: tuple(int(part) for part in cid.split(".")[1:]),
    )


def build_isolated_trial_evidence(
    control_id: str,
    *,
    case: str = "met",
    assessment_id: str = ISOLATED_ASSESSMENT_ID,
) -> tuple[list[dict[str, Any]], str]:
    """Build deterministic isolated synthetic evidence for one control without touching DB."""
    profile = matrix_profiles()[control_id]
    now = datetime.now(UTC)
    observed_at = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    valid_until = (now.replace(hour=0, minute=0, second=0, microsecond=0)).replace(
        year=now.year + 1
    ).isoformat()
    effective_at = now.replace(
        month=1, day=1, hour=0, minute=0, second=0, microsecond=0
    ).isoformat()
    expires_at = now.replace(
        year=now.year + 2, month=1, day=1, hour=0, minute=0, second=0, microsecond=0
    ).isoformat()

    packet: dict[str, Any] = {
        "protocol": "control-record-evidence-v1",
        "rules_version": MATRIX_VERSION,
        "assessment_id": assessment_id,
        "control_id": control_id,
        "target_id": "isolated-qwen56-trial-01",
        "observed_at": observed_at,
        "valid_until": valid_until,
        "policy_version": "research-trial-v1",
        "is_synthetic": True,
        "policy_scope": {
            "target_id": "isolated-qwen56-trial-01",
            "effective_at": effective_at,
            "expires_at": expires_at,
        },
        "origin_reference": "Isolated synthetic trial record for qwen56 checkpoint",
        "facts": {},
        "policy": {},
    }
    for rule in profile["checks"]:
        op = rule["op"]
        left: Any = ["trial-record-01"]
        right: Any = ["trial-record-01"]
        if op in ("max", "min"):
            left = right = 5
        elif op == "equal":
            is_sha = "sha256" in rule["left"] or "sha256" in rule["right"]
            left = right = ("a" * 64) if is_sha else "trial-version-01"
        elif op in ("before", "fresh"):
            left = effective_at
            right = valid_until
        packet["facts"][rule["left"]] = left
        target_map = packet["policy"] if rule.get("policy") else packet["facts"]
        target_map[rule["right"]] = right

    expected = "Compliant"
    if case == "not_met":
        expected = "Non-Compliant"
        for rule in profile["checks"]:
            _violate_rule(packet, rule, expires_at)
    elif case == "partial":
        expected = "Partially Compliant"
        first = profile["checks"][0]
        if first["op"] in ("subset", "same_set"):
            packet["facts"][first["right"]] = []
        else:
            _violate_rule(packet, first, expires_at)

    serialized = json.dumps(packet, ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
    evidence = [
        {
            "evidence_id": f"TRIAL-{control_id.replace('.', '-')}",
            "control_id": control_id,
            "evidence_type": "EVID_DOC_CONFIGURATION",
            "source": f"isolated-trial://{control_id}/record.json",
            "sha256_hash": digest,
            "content": serialized,
            "is_synthetic": True,
        }
    ]
    return evidence, expected


def _violate_rule(packet: dict[str, Any], rule: dict[str, Any], future_iso: str) -> None:
    op = rule["op"]
    left = rule["left"]
    if op in ("subset", "same_set"):
        packet["facts"][left] = [f"unauthorized-{left}"]
    elif op == "max":
        packet["facts"][left] = 999
    elif op == "min":
        packet["facts"][left] = 0
    elif op == "equal":
        is_sha = "sha256" in left or "sha256" in rule["right"]
        packet["facts"][left] = ("b" * 64) if is_sha else "mismatched-version"
    else:
        packet["facts"][left] = future_iso


def load_checkpoint(path: Path) -> dict[str, Any]:
    """Load existing checkpoint JSON if present, otherwise return empty shell."""
    if not path.is_file():
        return {"protocol": CHECKPOINT_PROTOCOL, "results": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("results"), dict):
        raise ValueError(f"Checkpoint file '{path}' không đúng định dạng JSON hợp lệ.")
    return data


def save_checkpoint_atomic(path: Path, payload: dict[str, Any]) -> None:
    """Atomically persist checkpoint JSON via temp file + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    raw = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    tmp_path.write_text(raw, encoding="utf-8")
    os.replace(tmp_path, path)


@contextmanager
def _isolated_trial_collector(sources_by_control: dict[str, list[dict[str, Any]]]):
    """Temporarily bind database.collect_user_evidence to isolated in-memory trial fixtures."""
    orig_collect = database.collect_user_evidence

    def fake_collect(control_id: str, assessment_id: str):
        return deepcopy(sources_by_control.get(control_id, [])), {"isolated_trial": True}

    database.collect_user_evidence = fake_collect
    try:
        yield
    finally:
        database.collect_user_evidence = orig_collect


def evaluate_single_control_real(
    control_id: str,
    *,
    case: str = "met",
    graph: Any | None = None,
) -> dict[str, Any]:
    """Run one control through LangGraph ReAct with real Ollama and return structured metrics."""
    evidences, expected = build_isolated_trial_evidence(control_id, case=case)
    compiled = graph or graph_builder.build_iso_agent_graph()
    initial_state: dict[str, Any] = {
        "assessment_id": ISOLATED_ASSESSMENT_ID,
        "source_mode": "user_evidence_only",
        "react_enabled": True,
        "control_id": control_id,
        "control_name": f"ISO/IEC 27001:2022 {control_id}",
        "objective": f"Đánh giá hồ sơ tuân thủ {control_id} theo bộ luật nghiên cứu.",
        "collected_evidences": [],
        "deterministic_rule": {},
        "compliance_status": "UNKNOWN",
        "confidence": 0.0,
        "rationale": "",
        "audit_trail": [],
        "validated_evidence_ids": [],
        "proposed_evidence_ids": [],
    }

    started = time.monotonic()
    with _isolated_trial_collector({control_id: evidences}):
        final_state = compiled.invoke(initial_state)
    elapsed = round(time.monotonic() - started, 3)

    audit_trail = list(final_state.get("audit_trail") or [])
    trace_info = summarize_execution_trace(audit_trail, react_enabled=True)
    selected_tools = [
        obs.get("tool")
        for obs in (final_state.get("react_observations") or [])
        if isinstance(obs, dict) and obs.get("tool")
    ]
    degraded = bool(trace_info["degraded"])
    selection_mode = (
        "REACT_DEGRADED_MODEL_ERROR" if degraded else REAL_SELECTION_MODE
    )
    actual_status = str(final_state.get("compliance_status") or "UNKNOWN")

    return {
        "control_id": control_id,
        "group": control_id.rsplit(".", 1)[0],
        "case": case,
        "status": "DEGRADED" if degraded else "COMPLETED",
        "selection_mode": selection_mode,
        "execution_mode": trace_info["execution_mode"],
        "degraded": degraded,
        "degraded_reason": trace_info["degraded_reason"],
        "selected_tools": selected_tools,
        "compliance_status": actual_status,
        "expected_status": expected,
        "matched_expected": actual_status == expected,
        "verified_evidence_ids": list(final_state.get("validated_evidence_ids") or []),
        "react_steps_count": len(trace_info["react_steps"]),
        "elapsed_seconds": elapsed,
        "ollama_num_ctx": runtime_config.ollama_num_ctx(),
        "completed_at": datetime.now(UTC).isoformat(),
    }


def run_checkpoint_batch(
    *,
    checkpoint_file: Path,
    controls: list[str] | None = None,
    resume: bool = False,
    num_ctx: int | None = None,
    timeout: float = 120.0,
    model: str | None = None,
    host: str | None = None,
    case: str = "met",
    evaluator: Any | None = None,
) -> dict[str, Any]:
    """Execute requested controls sequentially with atomic checkpoint persistence after each one."""
    prior_env = {
        key: os.environ.get(key)
        for key in (
            "OLLAMA_NUM_CTX",
            "ISO_REACT_DEADLINE_SECONDS",
            "ISO_EVALUATION_TIMEOUT_SECONDS",
            "OLLAMA_MODEL",
            "OLLAMA_HOST",
        )
    }
    try:
        if num_ctx is not None:
            os.environ["OLLAMA_NUM_CTX"] = str(int(num_ctx))
        os.environ["ISO_REACT_DEADLINE_SECONDS"] = str(float(timeout))
        os.environ["ISO_EVALUATION_TIMEOUT_SECONDS"] = str(float(timeout))
        if model:
            os.environ["OLLAMA_MODEL"] = model
        if host:
            os.environ["OLLAMA_HOST"] = host

        all_56 = sorted_56_controls()
        requested = list(controls) if controls else all_56
        invalid = [cid for cid in requested if cid not in matrix_profiles()]
        if invalid:
            raise ValueError(f"Control không nằm trong danh mục 56 control: {', '.join(invalid)}")

        state = load_checkpoint(checkpoint_file) if resume else {
            "protocol": CHECKPOINT_PROTOCOL,
            "results": {},
        }
        raw_results = state.get("results")
        results: dict[str, Any] = dict(raw_results) if isinstance(raw_results, dict) else {}
        compiled = None if evaluator is not None else graph_builder.build_iso_agent_graph()
        run_fn = evaluator or (
            lambda cid: evaluate_single_control_real(cid, case=case, graph=compiled)
        )

        skipped_resumed: list[str] = []
        executed_now: list[str] = []

        for cid in requested:
            existing = results.get(cid)
            if (
                resume
                and isinstance(existing, dict)
                and existing.get("status") == "COMPLETED"
                and existing.get("selection_mode") == REAL_SELECTION_MODE
            ):
                skipped_resumed.append(cid)
                continue

            outcome = run_fn(cid)
            results[cid] = outcome
            executed_now.append(cid)

            completed_entries = [
                r
                for r in results.values()
                if isinstance(r, dict) and r.get("status") == "COMPLETED"
            ]
            degraded_entries = [
                r
                for r in results.values()
                if isinstance(r, dict) and r.get("status") != "COMPLETED"
            ]
            elapsed_values = [
                float(r["elapsed_seconds"])
                for r in results.values()
                if isinstance(r, dict) and isinstance(r.get("elapsed_seconds"), (int, float))
            ]
            snapshot = {
                "protocol": CHECKPOINT_PROTOCOL,
                "model": os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
                "ollama_host": os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434"),
                "ollama_num_ctx": runtime_config.ollama_num_ctx(),
                "timeout_seconds": float(timeout),
                "selection_mode_target": REAL_SELECTION_MODE,
                "is_synthetic_trial": True,
                "updated_at": datetime.now(UTC).isoformat(),
                "summary": {
                    "total_controls_56": len(all_56),
                    "recorded_count": len(results),
                    "completed_count": len(completed_entries),
                    "degraded_count": len(degraded_entries),
                    "matched_expected_count": sum(
                        1 for r in completed_entries if r.get("matched_expected")
                    ),
                    "remaining_56_count": len(all_56) - len(completed_entries),
                    "avg_elapsed_seconds": (
                        round(sum(elapsed_values) / len(elapsed_values), 3)
                        if elapsed_values
                        else 0.0
                    ),
                    "executed_in_this_run": executed_now,
                    "skipped_from_checkpoint": skipped_resumed,
                },
                "results": results,
            }
            save_checkpoint_atomic(checkpoint_file, snapshot)

        final_snapshot = load_checkpoint(checkpoint_file)
        final_snapshot.setdefault("summary", {})["executed_in_this_run"] = executed_now
        final_snapshot["summary"]["skipped_from_checkpoint"] = skipped_resumed
        save_checkpoint_atomic(checkpoint_file, final_snapshot)
        return final_snapshot
    finally:
        for key, prev in prior_env.items():
            if prev is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = prev


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint-file", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument(
        "--controls",
        default="",
        help="Danh sách mã control ngăn cách bởi dấu phẩy (để trống = chạy đủ 56 control)",
    )
    parser.add_argument("--num-ctx", type=int, default=None)
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--model", default=None)
    parser.add_argument("--host", default=None)
    parser.add_argument("--case", choices=("met", "partial", "not_met"), default="met")
    args = parser.parse_args()

    selected = [item.strip() for item in args.controls.split(",") if item.strip()] or None
    snapshot = run_checkpoint_batch(
        checkpoint_file=args.checkpoint_file,
        controls=selected,
        resume=args.resume,
        num_ctx=args.num_ctx,
        timeout=args.timeout,
        model=args.model,
        host=args.host,
        case=args.case,
    )
    print(json.dumps(snapshot["summary"], ensure_ascii=False, indent=2))
    return 0 if snapshot["summary"]["degraded_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
