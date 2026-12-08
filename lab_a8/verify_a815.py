"""Run the A.8.15 logging trial and A.8.13 regression in disposable Docker containers."""

import argparse
import hashlib
import json
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from agent_core import a8_assessment as a8
from evidence_collectors import a815_logging
from evidence_collectors.a8_live import collect_live
from lab_a8.logging_trial import HOST, PORT


ROOT = Path(__file__).resolve().parents[1]
IMAGE = "iso-a8-live-lab:v2"
SCRIPT = "/logging_trial.py"


def docker(*args: str) -> bytes:
    return subprocess.check_output(["docker", *args], cwd=ROOT, timeout=25)


def wait_until(container: str, ready_file: str) -> None:
    for _ in range(30):
        check = subprocess.run(["docker", "exec", container, "test", "-f", ready_file], capture_output=True, timeout=5)
        if check.returncode == 0:
            return
        time.sleep(0.5)
    logs = docker("logs", "--tail", "12", container).decode("utf-8", errors="replace").strip()
    raise RuntimeError(f"Lab container {container[:12]} not ready. {logs}")


def start(containers: list[str], *args: str) -> str:
    container_id = docker(*args).decode("ascii").strip()
    if not re.fullmatch(r"[a-f0-9]{64}", container_id):
        raise RuntimeError("Unexpected Docker container ID")
    containers.append(container_id)
    return container_id


def lookup_receiver(container: str, event_id: str) -> tuple[bytes, dict | None, dict]:
    started = datetime.now(timezone.utc)
    for attempt in range(1, 4):
        raw = docker("exec", container, "python", SCRIPT, "receipt", event_id)
        receipt = json.loads(raw)
        if receipt is not None or attempt == 3:
            break
        time.sleep(0.5)
    return raw, receipt, {
        "event_id": event_id, "started_at": started.isoformat(),
        "finished_at": datetime.now(timezone.utc).isoformat(), "attempts": attempt,
        "found": receipt is not None,
    }


def exercise() -> dict:
    name = "iso-a8-lab-a815-" + uuid4().hex[:12]
    containers = []
    try:
        source = start(containers, "compose", "-p", name, "-f", "docker-compose.a8.yml", "run",
                       "--detach", "--no-deps", "--pull", "never", "--name", name, "a8-lab")
        wait_until(source, "/lab/ready")
        if docker("inspect", "--format", "{{.HostConfig.NetworkMode}}", source).strip() != b"none":
            raise RuntimeError("Source lab must have no external interfaces")
        receiver_name = name + "-receiver"
        receiver = start(containers, "run", "--detach", "--pull", "never", "--name", receiver_name,
                         "--network", "container:" + source, "--cap-drop", "ALL",
                         "--security-opt", "no-new-privileges",
                         "--env", "A815_RECEIVER_ASSET_ID=" + receiver_name,
                         "--mount", f"type=bind,source={ROOT / 'lab_a8' / 'logging_trial.py'},target={SCRIPT},readonly",
                         IMAGE, "python", SCRIPT, "receive")
        wait_until(receiver, "/lab/a815-receipts/ready")
        source_asset = docker("exec", source, "hostname").decode("ascii").strip()
        # Docker can share the hostname in container network mode. Use the inspected receiver name.
        receiver_asset = docker("inspect", "--format", "{{.Name}}", receiver).decode("ascii").strip().removeprefix("/")
        if source == receiver or receiver_asset != receiver_name:
            raise RuntimeError("Receiver container identity does not match the trial configuration")
        docker("exec", source, "python", SCRIPT, "configure")
        forwarding = json.loads(docker("exec", source, "cat", "/lab/a815/forwarding.json"))

        controls = {control["control_id"]: control for control in a8.catalog("live")}
        control = controls["A.8.15"]
        cases = []
        for profile, expected, integrity, expected_delivery, expected_result in (
            ("conforming", "Compliant", True, "matched", "Compliant"),
            ("mixed", "Partially Compliant", False, "matched", "Compliant"),
            ("incomplete", "Compliant", True, "insufficient_evidence", "Insufficient Evidence"),
        ):
            event_id = docker("exec", source, "python", SCRIPT, "emit", profile).decode("ascii").strip()
            evidence = collect_live(profile, control, container=name)
            if evidence["asset_id"] != source_asset:
                raise RuntimeError("Source observation belongs to a different asset")
            log = next(item["content"] for item in evidence["artifacts"] if item["artifact"] == "application.log")
            raw_receipt, receipt, lookup = lookup_receiver(receiver, event_id)
            delivery = a815_logging.match_delivery(log, source_asset, datetime.fromisoformat(lookup["finished_at"]),
                                                   receipt, receiver_asset)
            if delivery["event_id"] != event_id:
                raise RuntimeError("Source event differs from the emitted event")
            result = a8.assess(control, evidence, "rules")
            receiver_artifact = None if receipt is None else {
                "artifact": f"{event_id}.json", "content": raw_receipt.decode("utf-8"),
                "sha256": hashlib.sha256(raw_receipt).hexdigest(),
            }
            delivery_source = {
                "scope": "isolated lab: forwarding one application event",
                "forwarding": forwarding, "receiver_asset_id": receiver_asset,
                "source_evidence_id": evidence["evidence_id"], "source_sha256": evidence["source_sha256"],
                "receiver_receipt_sha256": receiver_artifact["sha256"] if receiver_artifact else None,
                "lookup": lookup, "observation": delivery,
                "facts": {"log_delivery_confirmed": a815_logging.delivery_fact(delivery)},
            }
            delivery_source["evidence_id"] = "A815-DELIVERY-" + a8.digest(delivery_source)[:24]
            delivery_result = a8.rules(delivery_source)
            passed = (
                result["status"] == expected and
                evidence["facts"] == {"audit_logs_enabled": True, "logs_integrity_protected": integrity} and
                delivery["status"] == expected_delivery and delivery_result["status"] == expected_result
            )
            cases.append(dict(profile=profile, event_id=event_id, expected=expected, evidence=evidence, result=result,
                              expected_delivery=expected_delivery, delivery=delivery, passed=passed,
                              receiver_artifact=receiver_artifact, delivery_evidence=delivery_source,
                              delivery_result=delivery_result, forwarding_held_for_control=profile == "incomplete"))
            print(f"{profile}: {event_id} local={result['status']} / delivery={delivery_result['status']}")

        regression = []
        backup_control = controls["A.8.13"]
        for profile, expected in (("conforming", "Compliant"), ("mixed", "Partially Compliant"),
                                  ("incomplete", "Insufficient Evidence"), ("nonconforming", "Non-Compliant")):
            evidence = collect_live(profile, backup_control, container=name)
            status = a8.assess(backup_control, evidence, "rules")["status"]
            passed = evidence["asset_id"] == source_asset and status == expected
            regression.append(dict(profile=profile, status=status, expected=expected, facts=evidence["facts"],
                                   evidence_id=evidence["evidence_id"], source_sha256=evidence["source_sha256"], passed=passed))
        return dict(scope="isolated-synthetic-application-log-delivery", control=control, assessor="rules",
                    implementation_sha256=a8.implementation_hash(),
                    topology=dict(source_asset=source_asset, receiver_asset=receiver_asset, receiver_container_id=receiver,
                                  listener=f"{HOST}:{PORT}", network="shared loopback, no external interfaces"),
                    passed=all(row["passed"] for row in cases + regression), cases=cases, a813_regression=regression)
    finally:
        for container in reversed(containers):
            subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL, timeout=15)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output already exists")
    if not args.output.parent.is_dir():
        parser.error("Output directory does not exist")
    report = exercise()
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(f"A.8.13 regression: {sum(row['passed'] for row in report['a813_regression'])}/4")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
