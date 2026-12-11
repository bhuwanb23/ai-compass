"""Buzzword/hype scoring via the Rust extension, mirroring verdict signals.

Delegates to ``compass_core.score_buzzword_density`` when the extension is
loaded and otherwise returns the same ``unavailable``/``insufficient_input``
shapes the verdict route uses, so callers never mistake a missing heuristic
for a zero score.
"""
from __future__ import annotations

import importlib
from typing import Any

VALUE_TYPE = "bounded_lexical_heuristic_not_probability"


def score_hype(description_text: str | None) -> dict[str, Any]:
    """Return a buzzword-density signal dict for the supplied description."""
    if not description_text or not description_text.strip():
        return {
            "value": None,
            "value_type": VALUE_TYPE,
            "status": "insufficient_input",
            "input_used": None,
        }
    try:
        compass_core = importlib.import_module("compass_core")
    except Exception:
        return {
            "value": None,
            "value_type": VALUE_TYPE,
            "status": "unavailable",
            "input_used": "description_text",
            "reason": "rust_module_not_loaded",
        }
    try:
        value = float(compass_core.score_buzzword_density(description_text))
    except Exception as exc:  # keep the failure class, not provider detail
        return {
            "value": None,
            "value_type": VALUE_TYPE,
            "status": "unavailable",
            "input_used": "description_text",
            "reason": f"rust_signal_error:{type(exc).__name__}",
        }
    return {
        "value": value,
        "value_type": VALUE_TYPE,
        "status": "computed",
        "input_used": "description_text",
    }
