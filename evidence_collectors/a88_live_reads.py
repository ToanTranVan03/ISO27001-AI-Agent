"""Fixed read-only checks for the authorized disposable Debian container."""

import hashlib
import json
import os
import subprocess
from datetime import UTC, datetime

ASSESSMENT = "781f9732-aab8-46ec-9399-d2f51d201d9e"
ASSET = "08b11382ce927bf278f4483458986278480291bb6c7f83938b41771c2f11ec03"
IMAGE = "sha256:a3dd6dab7ee049312b2721cd6c350cf9b98b34543a11f50788586751048cc3db"
COMMANDS = {
    "live_package_versions": ("dpkg-query", "-W", "-f=${Package}\t${Version}\n", "base-files", "dpkg"),
    "live_os_configuration": ("cat", "/etc/os-release"),
}


def available(assessment, control):
    return (
        os.getenv("ISO_A88_REACT_LIVE_READS") == "1"
        and not os.getenv("ISO_A88_CRITERIA_VM_ASSET_ID")
        and assessment == ASSESSMENT and control == "A.8.8"
    )


def docker_read(args, timeout):
    return subprocess.check_output(["docker", *args], timeout=timeout).decode("utf-8")


def collect(tool, assessment, control, timeout):
    if not available(assessment, control) or tool not in COMMANDS:
        raise ValueError("Live tool is outside the authorized assessment")
    if timeout <= 1:
        raise TimeoutError("Insufficient collection time")
    step_timeout = min(4, timeout / 2)
    identity = docker_read(
        ("inspect", "--type", "container", "--format", "{{.Id}} {{.Image}} {{.State.Running}}", ASSET),
        step_timeout,
    ).strip()
    if identity != f"{ASSET} {IMAGE} true":
        raise ValueError("Lab asset identity or image mismatch")
    content = docker_read(("exec", ASSET, *COMMANDS[tool]), step_timeout)
    if not content.strip() or len(content.encode("utf-8")) > 4096:
        raise ValueError("Empty or oversized lab observation")
    observation = {
        "asset_id": ASSET, "image_digest": IMAGE, "assessment_id": assessment,
        "observed_at": datetime.now(UTC).isoformat(), "tool": tool, "output": content,
        "scope": "Disposable Debian container only. No host OS patch or vulnerability history.",
    }
    serialized = json.dumps(observation, ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha256(serialized.encode()).hexdigest()
    return {
        "evidence_id": f"LIVE-A88-{digest[:20]}", "sha256_hash": digest,
        "evidence_type": "LAB_READONLY", "source": f"a8-capture://{ASSET}/{tool}",
        "content": serialized,
    }
