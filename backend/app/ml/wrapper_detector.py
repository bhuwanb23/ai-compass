"""Semantic wrapper detector (MiniLM baseline is not implemented).

Phase 3.5 requires a trained/loaded embedding baseline and an evaluation
protocol. Until then this module reports ``not_implemented`` honestly and
never returns a similarity score.
"""
from __future__ import annotations

from typing import Any

NOTE = (
    "Semantic wrapper detection is not implemented; no similarity was computed. "
    "It requires the Phase 3.5 embedding baseline and evaluation protocol."
)


def wrapper_detector_status() -> dict[str, Any]:
    """Report implementation status without claiming a computed similarity."""
    return {"status": "not_implemented", "note": NOTE}


def detect_wrapper(*_args: Any, **_kwargs: Any) -> dict[str, Any]:
    """Refuse honestly until the baseline exists (no fabricated similarity)."""
    raise NotImplementedError(NOTE)
