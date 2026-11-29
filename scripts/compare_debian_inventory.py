"""Compare the main assessment graph with Debian inventory on an isolated lab copy."""

import argparse
import hashlib
import json
import os
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from agent_core.graph_builder import build_iso_agent_graph

IMAGE = "sha256:a3dd6dab7ee049312b2721cd6c350cf9b98b34543a11f50788586751048cc3db"
PACKAGE = "base-files"
APPROVED = "12.4+deb12u15"
CONTROL = "A.8.19"
CRITERION = "installed_software_approved"
RUBRIC = {
    "Compliant": "Projected single-package lab criterion: installed package and exact version match the approved list.",
    "Partially Compliant": "Not used in this single-package test.",
    "Non-Compliant": "Package is installed but its version is not in the supplied approved list.",
    "Insufficient Evidence": "Inventory is unavailable or the approved list is missing.",
}
CASES = (
    ("approved", APPROVED, "Compliant"),
    ("outside-list", "12.4+deb12u14", "Non-Compliant"),
    ("missing-policy", None, "Insufficient Evidence"),
)


def docker(*args):
    return subprocess.check_output(["docker", *args], timeout=20).decode("utf-8").strip()


def archive(path, value):
    raw = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(raw)
    return hashlib.sha256(raw).hexdigest()


def measure(read):
    started_at = datetime.now(UTC).isoformat()
    tick = time.monotonic()
    result = read()
    return result, {"started_at": started_at, "finished_at": datetime.now(UTC).isoformat(),
                    "elapsed_seconds": round(time.monotonic()-tick, 6)}


def reference_status(raw, approved):
    fields = raw.split("\t")
    if len(fields) != 3 or fields[:2] != [PACKAGE, "installed"] or not approved:
        return "Insufficient Evidence"
    return "Compliant" if fields[2] == approved else "Non-Compliant"


def run_case(directory, asset, name, approved, expected, policy_hash):
    def collect(state):
        raw = docker("exec", asset, "dpkg", "--status", PACKAGE)
        source = {
            "asset_id": asset, "package": PACKAGE, "raw_dpkg_status": raw,
            "approved_version": approved, "policy_sha256": policy_hash,
            "observed_at": datetime.now(UTC).isoformat(),
        }
        source_hash = archive(directory/f"{name}-agent-source.json", source)
        source_id = f"LAB-{source_hash[:20]}"
        state["collected_evidences"] = [{"evidence_id": source_id, "content": json.dumps(source)}]
        state["audit_trail"].append(f"COLLECT dpkg --status; evidence={source_id}; sha256={source_hash}")
        return state

    graph = build_iso_agent_graph(lab_collector=collect, lab_rubric=RUBRIC)
    graph_state = {
        "control_id": CONTROL, "control_name": f"{CONTROL} / {CRITERION} / {PACKAGE} only",
        "audit_trail": [], "collected_evidences": [],
    }
    try:
        result, timing = measure(lambda: graph.invoke(graph_state))
        agent = {key: result.get(key) for key in (
            "compliance_status", "rationale", "proposed_evidence_ids",
            "validated_evidence_ids", "audit_trail",
        )}
        agent.update(timing)
    except Exception as exc:
        agent = {"engine_error": type(exc).__name__, "message": str(exc)[:300]}
    fmt = "${Package}\t${db:Status-Status}\t${Version}\n"
    raw, timing = measure(lambda: docker("exec", asset, "dpkg-query", "-W", f"-f={fmt}", PACKAGE))
    reference = {"asset_id": asset, "raw": raw, "decision": reference_status(raw, approved),
                 "policy_sha256": policy_hash, **timing}
    agent.update(asset_id=asset, run_id=f"{asset[:12]}-{name}", model="qwen2.5:7b",
                 policy_sha256=policy_hash)
    archive(directory/f"{name}-agent.json", agent)
    archive(directory/f"{name}-debian-reference.json", reference)
    return {"case": name, "expected": expected, "agent": agent, "reference": reference}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    os.environ.update(OLLAMA_HOST="http://127.0.0.1:11434", OLLAMA_MODEL="qwen2.5:7b")
    policy = {"version": "a819-package-admission-lab-v1", "criterion": CRITERION, "package": PACKAGE,
              "rubric": RUBRIC, "cases": [dict(case=n, approved_version=v, expected=e) for n,v,e in CASES]}
    policy_hash = archive(args.output/"frozen-policy.json", policy)
    label = f"iso-a819-compare-{uuid4().hex[:10]}"
    asset = docker("run", "--detach", "--rm", "--pull=never", "--network=none", "--read-only",
                   "--cap-drop=ALL", "--security-opt=no-new-privileges", "--name", label,
                   "--entrypoint", "/bin/sleep", IMAGE, "900")
    try:
        snapshot = docker("exec", asset, "sha256sum", "/var/lib/dpkg/status", "/etc/os-release")
        metadata = {"asset_id": asset, "image": IMAGE, "snapshot": snapshot,
                    "reference_version": docker("exec", asset, "dpkg-query", "--version").splitlines()[0],
                    "profile": f"dpkg-query exact package selection: {PACKAGE}",
                    "optional_tools": docker("exec", asset, "sh", "-c",
                                             "command -v lynis || echo lynis_absent; command -v oscap || echo oscap_absent")}
        archive(args.output/"asset.json", metadata)
        cases = [run_case(args.output, asset, *case, policy_hash) for case in CASES]
        identical = snapshot == docker("exec", asset, "sha256sum", "/var/lib/dpkg/status", "/etc/os-release")
        archive(args.output/"comparison.json", {**metadata, "snapshot_unchanged": identical, "cases": cases})
        print(f"{args.output}: {asset[:12]}, snapshot_unchanged={identical}")
    finally:
        docker("stop", asset)


if __name__ == "__main__":
    main()
