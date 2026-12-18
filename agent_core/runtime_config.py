"""Centralized runtime configuration for local Ollama inference and timeouts.

Synchronizes `num_ctx` across ReAct tool selection, evaluation, A.8.8 criterion
assessment, remediation proposals, and development-lab runs to prevent Ollama
from evicting and reloading the model KV cache on low-VRAM hosts when switching
between mismatched context lengths (previously 4096 vs. 16384).
"""

from __future__ import annotations

import os

DEFAULT_OLLAMA_NUM_CTX = 8192
MIN_OLLAMA_NUM_CTX = 2048
MAX_OLLAMA_NUM_CTX = 32768

DEFAULT_REACT_DEADLINE_SECONDS = 35.0
DEFAULT_EVALUATION_TIMEOUT_SECONDS = 45.0
DEFAULT_PROPOSAL_TIMEOUT_SECONDS = 180.0


def ollama_num_ctx(default: int = DEFAULT_OLLAMA_NUM_CTX) -> int:
    """Return a unified, bounded Ollama `num_ctx` from `OLLAMA_NUM_CTX`."""
    raw = os.getenv("OLLAMA_NUM_CTX")
    if raw is None or not raw.strip():
        return default
    try:
        parsed = int(raw.strip())
    except ValueError:
        return default
    return max(MIN_OLLAMA_NUM_CTX, min(MAX_OLLAMA_NUM_CTX, parsed))


def _bounded_float_env(name: str, default: float, *, minimum: float, maximum: float) -> float:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        parsed = float(raw.strip())
    except ValueError:
        return default
    return max(minimum, min(maximum, parsed))


def react_deadline_seconds(default: float = DEFAULT_REACT_DEADLINE_SECONDS) -> float:
    """Return ReAct collection deadline in seconds (`ISO_REACT_DEADLINE_SECONDS`)."""
    return _bounded_float_env(
        "ISO_REACT_DEADLINE_SECONDS", default, minimum=5.0, maximum=600.0
    )


def evaluation_timeout_seconds(default: float = DEFAULT_EVALUATION_TIMEOUT_SECONDS) -> float:
    """Return standard evaluation HTTP timeout in seconds (`ISO_EVALUATION_TIMEOUT_SECONDS`)."""
    return _bounded_float_env(
        "ISO_EVALUATION_TIMEOUT_SECONDS", default, minimum=5.0, maximum=600.0
    )


def proposal_timeout_seconds(default: float = DEFAULT_PROPOSAL_TIMEOUT_SECONDS) -> float:
    """Return remediation proposal HTTP timeout in seconds (`ISO_PROPOSAL_TIMEOUT_SECONDS`)."""
    return _bounded_float_env(
        "ISO_PROPOSAL_TIMEOUT_SECONDS", default, minimum=15.0, maximum=600.0
    )
