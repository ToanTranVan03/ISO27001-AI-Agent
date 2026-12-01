import argparse
import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from evidence_collectors.a8_live import _parse, evaluate_extended

BASELINE_SHA = "8137fcba28698b1261019a05f8edbd1e7c1bcdb41955b22e7ef5cdf73c580eb3"
BASELINE_FIELDS = (
    "assessment_id", "finding_id", "control_id", "scope", "os_release",
    "container_id", "image_digest", "dpkg_query_version", "probe_sha256", "advisory_sha256",
)
REPORT_KIND = "CONTAINER_INVENTORY_SYNTHETIC_ADVISORY"


def load_baseline(path: Path) -> dict:
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != BASELINE_SHA:
        raise ValueError("The original baseline SHA-256 does not match.")
    return json.loads(content)


def docker(*args: str) -> bytes:
    return subprocess.check_output(["docker", *args], timeout=20)


def collect(baseline: dict, purpose: str) -> dict:
    container, image = docker(
        "inspect", "--type", "container", "--format", "{{.Id}} {{.Image}}", "iso-a8-lab"
    ).decode().split()
    if (container, image) != (baseline["container_id"], baseline["image_digest"]):
        raise ValueError("Container identity or image changed; establish a new baseline.")
    probe_hash = docker("exec", container, "sha256sum", "/extended_probe.py").decode().split()[0]
    version = docker("exec", container, "dpkg-query", "--version").decode().splitlines()[0]
    if probe_hash != baseline["probe_sha256"] or version != baseline["dpkg_query_version"]:
        raise ValueError("Probe or package inventory tool changed.")
    fields = _parse(docker("exec", container, "/bin/sh", "/live_probe.sh", "mixed", "A.8.8"))
    probe = json.loads(fields["probe.json"])
    obs = probe["observations"]
    if (
        probe["control_id"] != "A.8.8"
        or fields["asset_id"] != probe["asset_id"]
        or probe["asset_id"] != baseline["raw_probe"]["asset_id"]
        or fields["observed_at"] != probe["observed_at"]
        or probe["collection_errors"]
        or obs["inventory_rc"] != 0
        or not obs["inventory"].strip()
    ):
        raise ValueError("Incomplete observation or conflicting asset metadata.")
    advisory = json.dumps(obs["advisory_catalog"], sort_keys=True).encode()
    advisory_hash = hashlib.sha256(advisory).hexdigest()
    if advisory_hash != baseline["advisory_sha256"]:
        raise ValueError("Synthetic advisory catalogue changed.")
    observed_at = datetime.fromisoformat(probe["observed_at"])
    if observed_at <= datetime.fromisoformat(baseline["raw_probe"]["observed_at"]):
        raise ValueError("Observation must be newer than the baseline.")
    facts, issues = evaluate_extended("A.8.8", obs, observed_at)
    return {
        **{key: baseline[key] for key in BASELINE_FIELDS},
        "kind": REPORT_KIND,
        "purpose": purpose,
        "profile": "mixed",
        "baseline_sha256": BASELINE_SHA,
        "periodicity_verified": False,
        "raw_probe": probe,
        "rubric_facts": facts,
        "rubric_issues": issues,
    }


def report_filename(asset_id: str, observed_at: datetime) -> str:
    stamp = observed_at.astimezone(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    return f"a88-inventory-{asset_id}-{stamp}.json"


def save_report(report: dict, directory: Path) -> tuple[Path, str]:
    probe = report["raw_probe"]
    timestamp = datetime.fromisoformat(probe["observed_at"]).astimezone(UTC)
    directory.mkdir(parents=True, exist_ok=True)
    for previous in directory.glob("a88-inventory-*.json"):
        try:
            prior = json.loads(previous.read_bytes())["raw_probe"]
            prior_asset = prior["asset_id"]
            prior_time = datetime.fromisoformat(prior["observed_at"])
        except (KeyError, TypeError, ValueError):
            continue
        if prior_asset == probe["asset_id"] and prior_time == timestamp:
            raise ValueError(f"Observation already archived in {previous.name}.")
    output = directory / report_filename(probe["asset_id"], timestamp)
    payload = (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    digest = hashlib.sha256(payload).hexdigest()
    with output.open("xb") as handle:
        handle.write(payload)
    with output.with_suffix(".sha256").open("x", encoding="ascii") as handle:
        handle.write(f"{digest}  {output.name}\n")
    return output, digest


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Repeat the read-only A.8.8 Linux container inventory.",
    )
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--purpose", choices=("smoke", "collection"), required=True)
    args = parser.parse_args()
    try:
        report = collect(load_baseline(args.baseline), args.purpose)
        output, digest = save_report(report, args.output_dir)
        print(f"{output} SHA-256 {digest}")
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Collection failed: {exc}\n")


if __name__ == "__main__":
    main()
