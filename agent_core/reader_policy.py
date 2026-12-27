"""Optional server-side dependencies for stored readers, scoped to one assessment."""

import json
import os
from uuid import UUID

from agent_core.react_collection import TOOLS


def prerequisites(assessment_id: str, control_id: str) -> dict[str, str]:
    raw = os.getenv("ISO_READER_POLICY", "")
    if not raw:
        return {}
    policy = json.loads(raw)
    if not isinstance(policy, dict) or set(policy) != {
        "assessment_id",
        "control_id",
        "before",
        "after",
    }:
        raise ValueError("Invalid reader policy fields")
    if not all(isinstance(v, str) for v in policy.values()):
        raise ValueError("Invalid reader policy values")
    first, second = policy["before"], policy["after"]
    if first not in TOOLS or second not in TOOLS or first == second:
        raise ValueError("Invalid stored reader dependency")
    if (
        str(UUID(policy["assessment_id"])) != str(assessment_id)
        or policy["control_id"] != control_id
    ):
        return {}
    return {second: first}
