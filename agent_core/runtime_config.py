"""Unified runtime configuration for Ollama context window and agent timeouts."""

from __future__ import annotations

import math
import os

DEFAULT_OLLAMA_NUM_CTX = 8192
MIN_OLLAMA_NUM_CTX = 2048
MAX_OLLAMA_NUM_CTX = 32768

DEFAULT_REACT_DEADLINE_SECONDS = 35.0
DEFAULT_EVALUATION_TIMEOUT_SECONDS = 45.0
DEFAULT_PROPOSAL_TIMEOUT_SECONDS = 180.0
MIN_TIMEOUT_SECONDS = 5.0
MIN_PROPOSAL_TIMEOUT_SECONDS = 15.0
MAX_TIMEOUT_SECONDS = 600.0


def _read_int_in_range(name: str, default: int, minimum: int, maximum: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        value = int(raw.strip())
    except ValueError:
        return default
    if minimum <= value <= maximum:
        return value
    return default


def _read_float_in_range(name: str, default: float, minimum: float, maximum: float) -> float:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        value = float(raw.strip())
    except ValueError:
        return default
    if math.isfinite(value) and minimum <= value <= maximum:
        return value
    return default


def ollama_num_ctx() -> int:
    """Return consistent num_ctx across ReAct tool selection, evaluation, and proposal."""
    return _read_int_in_range(
        "OLLAMA_NUM_CTX",
        DEFAULT_OLLAMA_NUM_CTX,
        MIN_OLLAMA_NUM_CTX,
        MAX_OLLAMA_NUM_CTX,
    )


def react_deadline_seconds() -> float:
    """Return total ReAct collection deadline in seconds."""
    return _read_float_in_range(
        "ISO_REACT_DEADLINE_SECONDS",
        DEFAULT_REACT_DEADLINE_SECONDS,
        MIN_TIMEOUT_SECONDS,
        MAX_TIMEOUT_SECONDS,
    )


def evaluation_timeout_seconds() -> float:
    """Return single-shot model evaluation timeout in seconds."""
    return _read_float_in_range(
        "ISO_EVALUATION_TIMEOUT_SECONDS",
        DEFAULT_EVALUATION_TIMEOUT_SECONDS,
        MIN_TIMEOUT_SECONDS,
        MAX_TIMEOUT_SECONDS,
    )


def proposal_timeout_seconds() -> float:
    """Return AI remediation proposal HTTP timeout in seconds."""
    return _read_float_in_range(
        "ISO_PROPOSAL_TIMEOUT_SECONDS",
        DEFAULT_PROPOSAL_TIMEOUT_SECONDS,
        MIN_PROPOSAL_TIMEOUT_SECONDS,
        MAX_TIMEOUT_SECONDS,
    )


def runtime_summary() -> dict[str, int | float | str]:
    """Return active Ollama runtime configuration for diagnostics and audit logs."""
    return {
        "ollama_model": os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
        "ollama_num_ctx": ollama_num_ctx(),
        "react_deadline_seconds": react_deadline_seconds(),
        "evaluation_timeout_seconds": evaluation_timeout_seconds(),
        "proposal_timeout_seconds": proposal_timeout_seconds(),
    }
