"""Audit saved benchmark evidence without calling a model or opening a database."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from compliance_ai.assessments import case_result
from compliance_ai.benchmark import BenchCase, case_sources, reference_digest, score_predictions
from compliance_ai.catalog import Catalog, Policy
from compliance_ai.rules import Status

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ORIGINAL = (
    ROOT / "work/m1-m4-heldout-20-91211/benchmark/5fece2fd-98de-4904-a78a-477c3fb8a09d"
)
PAIR_ROOT = ROOT / "work/m4-paired-91216"
DEFAULT_LOCK = PAIR_ROOT / "locked/benchmark/2ace40a4-2882-41d2-a02b-752a69991d70"
DEFAULT_BEFORE = PAIR_ROOT / "before/benchmark/64e96e3c-b95c-4e43-9fb3-9ed13c473d6e"
DEFAULT_AFTER = PAIR_ROOT / "after/benchmark/dc706709-33f3-46ed-ac59-0a859113aa7a"
INPUT_HASHES = ("snapshot_sha256", "rubric_sha256", "reference_sha256")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line) for line in path.read_text(encoding="utf8").splitlines() if line.strip()
    ]


def unique(rows: list[dict], key: str, description: str) -> dict[str, dict]:
    identifiers = [row[key] for row in rows]
    require(len(identifiers) == len(set(identifiers)), f"Duplicate {description}")
    return dict(zip(identifiers, rows, strict=True))


def audit_run(directory: Path) -> dict:
    """Recalculate status metrics against the labels sealed by the saved reference digest."""
    names = (
        "input-lock.json",
        "manifest.json",
        "snapshot.json",
        "rubric.json",
        "cases.jsonl",
        "predictions.jsonl",
        "metrics.json",
        "tools.jsonl",
        "failures.jsonl",
    )
    for name in names:
        require((directory / name).is_file(), f"Missing artifact: {name}")
    blobs = {name: (directory / name).read_bytes() for name in names}
    hashes = {name: hashlib.sha256(raw).hexdigest() for name, raw in blobs.items()}
    manifest = json.loads(blobs["manifest.json"])
    lock = json.loads(blobs["input-lock.json"])
    snapshots = unique(json.loads(blobs["snapshot.json"]), "id", "snapshot case ID")
    selected = unique(jsonl(directory / "cases.jsonl"), "id", "selected case ID")
    require(set(snapshots) == set(selected), "Selected cases do not match snapshot")
    require(manifest["cases"] == len(snapshots), "Manifest case count mismatch")
    for key, filename in (("snapshot_sha256", "snapshot.json"), ("rubric_sha256", "rubric.json")):
        require(lock[key] == manifest[key] == hashes[filename], f"Input hash mismatch: {key}")
    require(lock["reference_sha256"] == manifest["reference_sha256"], "Reference hash mismatch")
    require(lock["locked_at"] == manifest["locked_at"], "Input lock timestamp mismatch")
    require(
        datetime.fromisoformat(lock["locked_at"])
        <= datetime.fromisoformat(manifest["generated_at"]),
        "Inputs were locked after results",
    )
    catalog = Catalog.model_validate_json(blobs["rubric.json"])
    criteria = {item.id: item for item in catalog.criteria}
    cases = {}
    for identifier, row in snapshots.items():
        require(
            set(row) == set(BenchCase.__dataclass_fields__), "Unexpected field in input snapshot"
        )
        require(
            all(
                selected[identifier][key] == row[key] for key in ("criterion", "scenario", "tenant")
            ),
            "Case identity differs between cases.jsonl and snapshot",
        )
        cases[identifier] = BenchCase(
            id=UUID(identifier),
            tenant=UUID(row["tenant"]),
            scenario=row["scenario"],
            criterion=row["criterion"],
            document=row["document"],
            facts=row["facts"],
            observed_at=datetime.fromisoformat(row["observed_at"]),
            exclusion=row["exclusion"],
            employees=row["employees"],
        )
    require(
        manifest["tenants"] == len({case.tenant for case in cases.values()}),
        "Manifest tenant count mismatch",
    )
    available = {
        identifier: {source["id"] for source in case_sources(case)}
        for identifier, case in cases.items()
    }
    predictions = jsonl(directory / "predictions.jsonl")
    grouped = {method: [] for method in manifest["methods"]}
    require(len(grouped) == len(manifest["methods"]), "Duplicate method declaration")
    labels: dict[UUID, Status] = {}
    reference_sources: dict[str, set[str]] = {}
    for row in predictions:
        require(row["method"] in grouped, "Undeclared method in predictions")
        require(row["id"] in cases, "Prediction references unknown case")
        key = UUID(row["id"])
        label = Status(row["reference"])
        require(key not in labels or labels[key] == label, "Reference differs between methods")
        labels[key] = label
        sources = set(row["reference_evidence_ids"])
        require(sources <= available[row["id"]], "Reference citation outside case snapshot")
        require(
            row["id"] not in reference_sources or reference_sources[row["id"]] == sources,
            "Reference citations differ between methods",
        )
        reference_sources[row["id"]] = sources
        require(
            set(row["evidence_ids"]) <= available[row["id"]], "Accepted citation outside snapshot"
        )
        grouped[row["method"]].append(row)
    require(
        reference_digest([case.id for case in cases.values()], labels) == lock["reference_sha256"],
        "Frozen reference digest mismatch",
    )
    tools = jsonl(directory / "tools.jsonl")
    tool_pairs = [(row["method"], row["case_id"]) for row in tools]
    require(len(tool_pairs) == len(set(tool_pairs)), "Duplicate tool outcome for method/case")
    for row in tools:
        require(row["method"] in grouped and row["case_id"] in cases, "Tool scope mismatch")
        require(
            set(row["source_ids"]) <= available[row["case_id"]], "Tool citation outside snapshot"
        )
    expected_metrics = json.loads(blobs["metrics.json"])
    measured = {}
    disagreements = []
    for method, rows in grouped.items():
        by_case = unique(rows, "id", f"prediction for {method}")
        require(set(by_case) == set(cases), f"Incomplete prediction coverage for {method}")
        pairs = [(labels[UUID(row["id"])], Status(row["prediction"])) for row in rows]
        scores = score_predictions(pairs)
        for key, value in scores.items():
            require(expected_metrics[method][key] == value, f"Saved metric differs: {method}/{key}")
        matches = sum(expected == predicted for expected, predicted in pairs)
        require(
            expected_metrics[method]["exact_matches"] == matches, f"Exact matches differ: {method}"
        )
        method_tools = [row for row in tools if row["method"] == method]
        if method in {"M3", "M4"}:
            require(
                {row["case_id"] for row in method_tools} == set(cases),
                f"Missing tool outcome for {method}",
            )
        else:
            require(
                not method_tools, f"Static/rule-only method has unexpected tool trace: {method}"
            )
        proposed = sum(len(row["proposed_evidence_ids"]) for row in rows)
        accepted = sum(len(row["evidence_ids"]) for row in rows)
        for field, count in (("proposed_citations", proposed), ("valid_citations", accepted)):
            require(
                expected_metrics[method][field] == count,
                f"Citation count differs: {method}/{field}",
            )
        measured[method] = {
            "matches": matches,
            "total": len(rows),
            "metrics": scores,
            "duration_seconds_recorded": expected_metrics[method]["duration_seconds"],
            "proposed_citations": proposed,
            "accepted_citations": accepted,
            "tool_outcomes": dict(Counter(row["execution"] for row in method_tools)),
            "action_and_verification_metrics": "N/A — observation-only dataset",
        }
        for row in rows:
            if row["prediction"] != row["reference"]:
                disagreements.append(
                    {
                        key: row.get(key)
                        for key in (
                            "method",
                            "id",
                            "evidence_shape",
                            "proposed",
                            "prediction",
                            "reference",
                            "gate",
                            "proposed_evidence_ids",
                            "evidence_ids",
                            "reference_evidence_ids",
                        )
                    }
                )
    rule_matches = 0
    for identifier, case in cases.items():
        result = case_result(
            criteria[case.criterion],
            Policy.model_validate(case.document),
            case.id,
            case.facts,
            case.observed_at,
            case.exclusion,
        )
        rule_matches += result.status == labels[case.id]
    calls = manifest.get("provider_calls", [])
    return {
        "run_id": directory.name,
        "passed": True,
        "mode": manifest["mode"],
        "split": manifest["split"],
        "model_recorded": manifest.get("model"),
        "model_options": manifest.get("model_options"),
        "model_digest_in_run_manifest": manifest.get("model_digest"),
        "m4_policy": manifest.get("m4_policy"),
        "input_lock": lock,
        "artifact_sha256": hashes,
        "full_case_coverage": True,
        "same_available_snapshot_for_all_methods": True,
        "snapshot_pool_limitation": (
            "M3/M4 may select no read; actual prompt contents can differ by method."
        ),
        "cases": len(cases),
        "tenants": manifest["tenants"],
        "methods": measured,
        "frozen_rubric_current_evaluator_matches": {"matched": rule_matches, "total": len(cases)},
        "provider_records": {
            "groups": len(calls),
            "case_calls": sum(len(row.get("case_calls", [])) for row in calls),
            "models": sorted({row["model"] for row in calls if row.get("model")}),
            "failed_calls_recorded": manifest.get("failed_calls"),
            "proof_scope": (
                "Saved provider trace metadata only; no new HTTP/model call in this audit."
            ),
        },
        "disagreements_by_method": dict(Counter(row["method"] for row in disagreements)),
        "disagreement_examples": [
            row
            for method in grouped
            for row in [item for item in disagreements if item["method"] == method][:3]
        ],
        "full_disagreements_source": "predictions.jsonl; exact file SHA-256 recorded above",
    }


def audit_paired(locked: Path, before: Path, after: Path, model_record: Path | None = None) -> dict:
    reports = [audit_run(path) for path in (locked, before, after)]
    for key in INPUT_HASHES:
        require(
            len({report["input_lock"][key] for report in reports}) == 1,
            f"Paired inputs differ: {key}",
        )
    require(reports[1]["model_recorded"] == reports[2]["model_recorded"], "Paired model differs")
    require(
        reports[1]["model_options"] == reports[2]["model_options"], "Paired model options differ"
    )

    def proposals(path):
        return {
            row["id"]: (row["proposed"], row["proposed_evidence_ids"])
            for row in jsonl(path / "predictions.jsonl")
            if row["method"] == "M4"
        }

    sidecar = None
    if model_record is not None and model_record.is_file():
        raw = model_record.read_bytes()
        model = json.loads(raw)
        require(model["name"] == reports[1]["model_recorded"], "Model sidecar name mismatch")
        sidecar = {
            "sha256": hashlib.sha256(raw).hexdigest(),
            "record": {
                key: model.get(key)
                for key in (
                    "name",
                    "digest",
                    "ollama_version",
                    "seed",
                    "temperature",
                    "num_predict",
                    "prompt_version",
                )
            },
            "scope": (
                "Historical sidecar; digest is not present in each individual provider response."
            ),
        }
    return {
        "passed": True,
        "lock_run": reports[0],
        "before": reports[1],
        "after": reports[2],
        "same_frozen_inputs": True,
        "raw_typed_proposals_and_citations_unchanged": proposals(before) == proposals(after),
        "tool_records_unchanged": jsonl(before / "tools.jsonl") == jsonl(after / "tools.jsonl"),
        "raw_proposal_scope": (
            "Saved typed status/citation IDs, not unrecorded free-form model text."
        ),
        "model_sidecar": sidecar,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path, default=DEFAULT_ORIGINAL)
    parser.add_argument("--paired-lock", type=Path, default=DEFAULT_LOCK)
    parser.add_argument("--paired-before", type=Path, default=DEFAULT_BEFORE)
    parser.add_argument("--paired-after", type=Path, default=DEFAULT_AFTER)
    parser.add_argument("--model-record", type=Path, default=PAIR_ROOT / "model.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = {
        "protocol": "saved-benchmark-artifact-audit-v1",
        "author": "Codex",
        "checked_at": datetime.now(UTC).isoformat(),
        "assessment_scope": "technical artifact audit",
        "expert_labels_added": 0,
        "expert_intake_checked": False,
        "expert_agreement": None,
        "ac13_official_status": "NOT_ASSIGNED_BY_ARTIFACT_AUDIT",
        "note": (
            "Technical artifact evidence is separate from expert validation; "
            "no official PASS assigned."
        ),
        "audit_code_sha256": {
            name: hashlib.sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            for name in (
                "scripts/audit_benchmark_artifacts.py",
                "src/compliance_ai/benchmark.py",
                "src/compliance_ai/rules.py",
                "src/compliance_ai/assessments.py",
            )
        },
    }
    try:
        report["original"] = audit_run(args.original)
        report["paired36"] = audit_paired(
            args.paired_lock,
            args.paired_before,
            args.paired_after,
            args.model_record,
        )
        report["passed"] = True
    except (OSError, ValueError, KeyError, TypeError) as error:
        report.update(passed=False, status="BLOCKED_OR_INVALID_ARTIFACT", error=str(error))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(
        json.dumps(
            {"passed": report["passed"], "output": str(args.output), "error": report.get("error")},
            ensure_ascii=False,
        )
    )
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
