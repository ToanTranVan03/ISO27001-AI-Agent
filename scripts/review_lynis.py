"""Offline comparison of A.8.8 reader outputs against Lynis on a disposable image."""

import argparse
import json
import subprocess
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from time import perf_counter

from evidence_collectors.a88_live_reads import COMMANDS


def docker(*args, timeout=30):
    return subprocess.check_output(["docker", *args], timeout=timeout).decode("utf8")


def compare(raw, report):
    fields = dict(line.split("=", 1) for line in report.splitlines() if "=" in line)
    os_info = dict(
        line.split("=", 1) for line in raw["live_os_configuration"].splitlines() if "=" in line
    )
    packages = dict(line.split("\t") for line in raw["live_package_versions"].splitlines())
    inventory = dict(
        p.split(",", 1) for p in fields["installed_packages_array"].split("|") if "," in p
    )
    pairs = {
        "os": (os_info["PRETTY_NAME"].strip('"'), fields["os_fullname"]),
        "release": (os_info["VERSION_ID"].strip('"'), fields["os_version"]),
        **{key: (packages[key], inventory.get(key)) for key in ("base-files", "dpkg")},
    }
    return {
        k: dict(reader=a, lynis=b, match=bool(a and b and a == b)) for k, (a, b) in pairs.items()
    }


def run(folder):
    folder.mkdir(parents=True, exist_ok=False)
    image = docker("image", "inspect", "--format", "{{.Id}}", "iso-review-lynis:local").strip()
    asset = docker(
        "run", "-d", "--rm", "--network", "none", "--entrypoint", "sleep", image, "300"
    ).strip()
    try:
        start = perf_counter()
        raw = {key: docker("exec", asset, *cmd) for key, cmd in COMMANDS.items()}
        read_time = perf_counter() - start
        start = perf_counter()
        docker("exec", asset, "lynis", "audit", "system", "--quick", "--no-colors", timeout=230)
        audit_time = perf_counter() - start
        report = docker("exec", asset, "cat", "/var/log/lynis-report.dat")
        (folder / "lynis.dat").write_bytes(report.encode())
        result = dict(
            asset=asset,
            image=image,
            observed=datetime.now(UTC).isoformat(),
            report_sha256=sha256(report.encode()).hexdigest(),
            reader_seconds=read_time,
            audit_seconds=audit_time,
            checks=compare(raw, report),
            raw=raw,
            scope="A.8.8 fixed reader commands only, no ISO verdict or model run",
        )
        (folder / "comparison.json").write_text(json.dumps(result, indent=2), encoding="utf8")
        print(result["checks"])
    finally:
        docker("stop", "-t", "1", asset)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)
