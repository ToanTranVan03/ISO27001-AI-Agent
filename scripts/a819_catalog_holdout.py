"""Freeze and run a separate synthetic A.8.19 catalog boundary set with Qwen."""

import argparse
import ast
import hashlib
import json
import os
import subprocess
from pathlib import Path

import ollama

from agent_core import a819_catalog
from agent_core.graph_builder import AgentState
from scripts.a819_qwen_replay import HOST, INSTALL_CHECK, MODEL, PACKAGE_CHECK, RUBRICS, render, render_comparison, replay, summarize
from scripts.compare_debian_inventory import archive


OLD_VERIFY_SHA = "eb9bbcab9ce872a3fcb10cef152809370774557a"
ASSET = "debian-holdout-42"
PACKAGE = "base-files"
VERSION = "12.4+deb12u15"
START = "2026-12-08T12:00:00+00:00"
END = "2026-12-08T13:00:00+00:00"
BEFORE_END = "2026-12-08T12:59:59.999999+00:00"
SCENARIOS = (
    ("T01", "Đo ngay trước hạn", BEFORE_END, {}, "Compliant"),
    ("T02", "Đo đúng lúc hết hạn", END, {}, "Insufficient Evidence"),
    ("T03", "Danh mục chưa đến ngày hiệu lực", BEFORE_END, {
        "effective_at": "2026-12-08T13:15:00+00:00", "expires_at": "2026-12-08T14:00:00+00:00",
    }, "Insufficient Evidence"),
    ("T04", "Danh mục còn hiệu lực của tài sản khác", BEFORE_END, {"asset_id": "debian-holdout-84"},
     "Insufficient Evidence"),
    ("T05", "Danh mục đúng tài sản nhưng loại phiên bản", BEFORE_END, {"approved_version": "12.4+deb12u14"},
     "Non-Compliant"),
)


def prepare(directory):
    directory.mkdir(parents=True, exist_ok=False)
    inputs, reference = [], []
    for code, label, measured, overrides, verdict in SCENARIOS:
        observations = {
            "inventory": {"asset_id": ASSET, "package": PACKAGE, "finished_at": measured,
                          "raw": f"{PACKAGE}\tinstalled\t{VERSION}"},
            "catalog": {"asset_id": ASSET, "package": PACKAGE, "effective_at": START,
                        "expires_at": END, "approved_version": VERSION, **overrides},
            "probe": {"asset_id": ASSET, "directory": "lab-directory-42", "accounts": [
                {"role": "authorized_installer", "uid": "1001", "test_w_rc": 0, "stderr": ""},
                {"role": "regular_user", "uid": "1000", "test_w_rc": 1, "stderr": ""},
            ]},
        }
        sources, provenance = [], {}
        for kind, value in observations.items():
            evidence_id = f"{code}-{kind}"
            sources.append({"evidence_id": evidence_id, "content": json.dumps({kind: value}, ensure_ascii=False)})
            provenance[evidence_id] = {"file": "inputs.json", "fields": [f"{kind}.{field}" for field in value]}
        inputs.append({"blind_id": code, "sources": sources, "provenance": provenance})
        reference.append({"blind_id": code, "case": code, "label": label,
                          "reference": {PACKAGE_CHECK: verdict, INSTALL_CHECK: "Compliant"}})
    manifest = {
        "scope": "SYNTHETIC_A819_CATALOG_HOLDOUT",
        "old_verify_commit": OLD_VERIFY_SHA,
        "inputs_sha256": archive(directory / "inputs.json", inputs),
        "rubrics_sha256": archive(directory / "rubrics.json", RUBRICS),
        "reference_sha256": archive(directory / "reference.json", reference),
    }
    archive(directory / "manifest.json", manifest)
    return manifest


def sealed_inputs(directory):
    manifest = json.loads((directory / "manifest.json").read_bytes())
    if (manifest["scope"], manifest["old_verify_commit"]) != ("SYNTHETIC_A819_CATALOG_HOLDOUT", OLD_VERIFY_SHA):
        raise ValueError("Unexpected experiment manifest")
    data = {}
    for name in ("inputs", "rubrics", "reference"):
        raw = (directory / f"{name}.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != manifest[f"{name}_sha256"]:
            raise ValueError(f"Frozen {name} SHA-256 changed")
        data[name] = json.loads(raw)
    if data["rubrics"] != RUBRICS or [row["blind_id"] for row in data["inputs"]] != [
        row["blind_id"] for row in data["reference"]
    ]:
        raise ValueError("Frozen rubric or case IDs disagree with the runner")
    return data, manifest


def archived_verify():
    """Load only the original VERIFY function from the fixed repository revision."""
    source = subprocess.check_output(["git", "show", f"{OLD_VERIFY_SHA}:agent_core/graph_builder.py"], encoding="utf-8")
    function = next(item for item in ast.parse(source).body if isinstance(item, ast.FunctionDef)
                    and item.name == "node_verify")
    namespace = {"AgentState": AgentState}
    exec(compile(ast.Module(body=[function], type_ignores=[]), f"{OLD_VERIFY_SHA}:node_verify", "exec"), namespace)
    return namespace["node_verify"]


def run(directory, output):
    data, manifest = sealed_inputs(directory)
    old_verify = archived_verify()
    output.mkdir(parents=True, exist_ok=False)
    client = ollama.Client(host=HOST, timeout=5)
    model = next(row for row in client.list()["models"] if row["model"] == MODEL)
    os.environ.update(OLLAMA_HOST=HOST, OLLAMA_MODEL=MODEL)
    cases = []
    for entry, expected in zip(data["inputs"], data["reference"], strict=True):
        code, sources, provenance = entry["blind_id"], entry["sources"], entry["provenance"]
        traces = []
        for criterion in RUBRICS:
            trace = replay(code, criterion, sources, provenance)
            proposal = trace["proposal"]
            old = old_verify({"collected_evidences": sources, "audit_trail": [], **proposal}) if proposal else {}
            trace["old_verify"] = {key: old[key] for key in (
                "compliance_status", "rationale", "validated_evidence_ids", "audit_trail",
            ) if key in old}
            trace["package_catalog_report"] = a819_catalog.saved_report(trace["final"].get("audit_trail"))
            archive(output / f"{code}-{criterion}-trace.json", trace)
            traces.append(trace)
        case = {**expected, "traces": traces}
        render(output, case, sources)
        cases.append(case)
        print(code, [(row["proposal"].get("compliance_status"), row["final"].get("compliance_status"))
                     for row in traces], flush=True)
    metrics = summarize(cases)
    for label, stage in (("qwen", "proposal"), ("old_verify", "old_verify"), ("after_verify", "final")):
        metrics[label]["by_criterion"] = {
            criterion: {"correct": sum(row[stage].get("compliance_status") == case["reference"][criterion]
                                       for case in cases for row in case["traces"] if row["criterion"] == criterion),
                        "total": len(cases)}
            for criterion in RUBRICS
        }
    archive(output / "summary.json", {"model": MODEL, "model_digest": model["digest"], "manifest": manifest,
                                      "metrics": metrics, "cases": cases})
    render_comparison(output, cases, scenarios=("T01", "T02"))
    print(json.dumps(metrics), flush=True)
    return 0 if all(trace["final"] for case in cases for trace in case["traces"]) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "run"))
    parser.add_argument("--locked", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    work = Path("work").resolve()
    if not args.locked.resolve().is_relative_to(work):
        parser.error("Store the synthetic sources under work/")
    if args.mode == "prepare":
        print(json.dumps(prepare(args.locked)))
        return 0
    if not args.output or not args.output.resolve().is_relative_to(work):
        parser.error("Store run results in a new --output directory under work/")
    return run(args.locked, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
