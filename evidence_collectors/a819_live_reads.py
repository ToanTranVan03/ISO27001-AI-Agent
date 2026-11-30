"""One approved-package criterion on the explicitly enabled Debian lab."""

import hashlib
import json
import os
from datetime import UTC, datetime

from evidence_collectors import a88_live_reads

ASSESSMENT = "c84866ac-69b2-46ba-8859-b86789b81901"
TOOL = "live_a819_package"
PACKAGE = "base-files"
VERSION = "a819-package-admission-lab-v1"
APPROVED = "12.4+deb12u15"
POLICY = {"version": VERSION, "package": PACKAGE, "approved_version": APPROVED}
POLICY_SHA256 = hashlib.sha256(json.dumps(POLICY, sort_keys=True).encode()).hexdigest()
RUBRIC = {
    "Compliant": "For base-files only: observed installed version equals the approved version.",
    "Non-Compliant": "For base-files only: observed installed version differs from the approved version.",
    "Partially Compliant": "Not applicable to this single-package check.",
}


def available(assessment, control):
    return (os.getenv("ISO_A819_REACT_LIVE_READS") == "1"
            and assessment == ASSESSMENT and control == "A.8.19")


def policy_source(sources):
    for source in sources:
        if (source.get("sha256_hash") != POLICY_SHA256
                or source.get("evidence_type") != "EVID_DOC_POLICY"
                or not source.get("source", "").startswith("upload-source://A.8.19/")):
            continue
        try:
            payload = json.loads(source["content"])
            if json.loads(payload["content"]) == POLICY:
                return source
        except (KeyError, TypeError, ValueError):
            continue
    return None


def collect(assessment, control, timeout):
    if not available(assessment, control) or timeout <= 1:
        raise ValueError("A.8.19 live read outside authorized scope or time")
    asset, image = a88_live_reads.ASSET, a88_live_reads.IMAGE
    step_timeout = min(4, timeout / 2)
    identity = a88_live_reads.docker_read(
        ("inspect", "--type", "container", "--format", "{{.Id}} {{.Image}} {{.State.Running}}", asset),
        step_timeout,
    ).strip()
    if identity != f"{asset} {image} true":
        raise ValueError("Lab asset identity or image mismatch")
    output = a88_live_reads.docker_read(
        ("exec", asset, "dpkg-query", "-W", "-f=${Package}\t${db:Status-Status}\t${Version}\n", PACKAGE),
        step_timeout,
    ).strip().split("\t")
    if len(output) != 3 or output[:2] != [PACKAGE, "installed"] or not output[2]:
        raise ValueError("Package inventory is incomplete")
    payload = {
        "assessment_id": assessment, "asset_id": asset, "image_digest": image,
        "observed_at": datetime.now(UTC).isoformat(), "tool": TOOL, "package": PACKAGE,
        "installed_version": output[2], "catalog_version": VERSION,
        "scope": "One representative package criterion, not full A.8.19.",
    }
    content = json.dumps(payload, sort_keys=True)
    digest = hashlib.sha256(content.encode()).hexdigest()
    return {"evidence_id": f"LIVE-A819-{digest[:20]}", "sha256_hash": digest,
            "evidence_type": "LAB_READONLY", "source": f"a8-capture://{asset}/{TOOL}",
            "content": content}
