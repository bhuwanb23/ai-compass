"""Load and query the source-backed Privacy DB.

Profiles are dated, source-backed snapshots of a vendor's stated training,
retention, and third-party-processing practices for a scoped product surface
and plan. They are not a safety rating, a privacy score, or a certification
that current behavior matches the snapshot.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from rapidfuzz import fuzz

from .config import BACKEND_ROOT, settings
from .trust_db_loader import _has_informative_token_overlap

DEFAULT_MATCH_THRESHOLD = 80.0

_PUBLIC_FIELDS = (
    "found",
    "match_name",
    "matched_term",
    "match_score",
    "record_id",
    "vendor",
    "product_surface",
    "plan_scope",
    "training_use",
    "retention",
    "third_party_processing",
    "data_types",
    "controls",
    "source_url",
    "source_title",
    "supplemental_source_urls",
    "checked_at",
    "confidence",
    "notes",
)


def privacy_db_path(path: str | Path | None = None) -> Path:
    """Resolve the configured Privacy DB path relative to the backend root."""
    configured = Path(path) if path is not None else Path(settings.privacy_db_path)
    if not configured.is_absolute():
        configured = BACKEND_ROOT / configured
    return configured.resolve()


def load_privacy_db(path: str | Path | None = None) -> dict[str, Any]:
    """Read the Privacy DB and validate the profiles collection."""
    source = privacy_db_path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Privacy DB file not found: {source}")
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read Privacy DB at {source}: {exc}") from exc

    if not isinstance(payload, dict):
        raise ValueError(f"Privacy DB at {source} must contain a JSON object")
    if not isinstance(payload.get("profiles"), list):
        raise ValueError(f"Privacy DB at {source} must contain a 'profiles' list")
    return payload


def _candidate_names(entry: Mapping[str, Any]) -> list[str]:
    """Return the canonical product name and explicit aliases."""
    values: list[Any] = [entry.get("product_name"), entry.get("name")]
    aliases = entry.get("aliases", entry.get("alias", []))
    if isinstance(aliases, str):
        values.append(aliases)
    elif isinstance(aliases, list):
        values.extend(aliases)

    result: list[str] = []
    seen: set[str] = set()
    for value in values:
        if isinstance(value, str) and value.strip():
            normalized = value.strip()
            key = normalized.casefold()
            if key not in seen:
                seen.add(key)
                result.append(normalized)
    return result


def _as_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if value is None:
        return []
    return [value]


def _notes_text(entry: Mapping[str, Any]) -> str:
    raw_notes = entry.get("notes", [])
    parts: list[str] = []
    if isinstance(raw_notes, str):
        parts.append(raw_notes)
    elif isinstance(raw_notes, list):
        parts.extend(str(note) for note in raw_notes if note)
    return " ".join(part.strip() for part in parts if part and part.strip())


def find_privacy_match(
    query: str,
    privacy_db: Mapping[str, Any],
    threshold: float = DEFAULT_MATCH_THRESHOLD,
) -> dict[str, Any] | None:
    """Return the best name/alias match only when its score is strictly >80.

    Mirrors the Trust DB matcher: non-exact matches also need an informative
    (non-generic) token overlap so a shared category word such as
    "assistant" cannot associate unrelated products.
    """
    if not isinstance(query, str) or not query.strip():
        return None

    profiles = privacy_db.get("profiles", [])
    if not isinstance(profiles, list):
        return None

    best: tuple[float, int, str, Mapping[str, Any]] | None = None
    normalized_query = query.strip()
    for entry in profiles:
        if not isinstance(entry, Mapping):
            continue
        canonical = entry.get("product_name") or entry.get("name")
        if not isinstance(canonical, str) or not canonical.strip():
            continue
        for candidate in _candidate_names(entry):
            exact = int(normalized_query.casefold() == candidate.casefold())
            if not exact and not _has_informative_token_overlap(
                normalized_query, candidate
            ):
                continue
            score = min(
                float(fuzz.WRatio(normalized_query, candidate)),
                float(fuzz.token_set_ratio(normalized_query, candidate)),
            )
            if best is None or (score, exact) > (best[0], best[1]):
                best = (score, exact, candidate, entry)

    if best is None or best[0] <= threshold:
        return None

    score, _exact, matched_term, entry = best
    return {
        "found": True,
        "match_name": str(entry.get("product_name") or entry.get("name")),
        "matched_term": matched_term,
        "match_score": round(score, 2),
        "record_id": entry.get("product_id"),
        "vendor": entry.get("vendor"),
        "product_surface": entry.get("product_surface"),
        "plan_scope": entry.get("plan_scope"),
        "training_use": entry.get("training_use"),
        "retention": entry.get("retention"),
        "third_party_processing": entry.get("third_party_processing"),
        "data_types": _as_list(entry.get("data_types")),
        "controls": _as_list(entry.get("controls")),
        "source_url": entry.get("source_url"),
        "source_title": entry.get("source_title"),
        "supplemental_source_urls": _as_list(entry.get("supplemental_source_urls")),
        "checked_at": entry.get("checked_at"),
        "confidence": entry.get("confidence"),
        "notes": _notes_text(entry),
    }


def empty_privacy_match() -> dict[str, Any]:
    """Return the stable no-match shape used by verdict and compare routes."""
    return {
        "found": False,
        "match_name": None,
        "matched_term": None,
        "match_score": None,
        "record_id": None,
        "vendor": None,
        "product_surface": None,
        "plan_scope": None,
        "training_use": None,
        "retention": None,
        "third_party_processing": None,
        "data_types": [],
        "controls": [],
        "source_url": None,
        "source_title": None,
        "supplemental_source_urls": [],
        "checked_at": None,
        "confidence": None,
        "notes": None,
    }


def public_privacy_match(result: Mapping[str, Any] | None) -> dict[str, Any]:
    """Strip internal fields from a matcher result for API serialization."""
    if result is None:
        return empty_privacy_match()
    return {key: result.get(key) for key in _PUBLIC_FIELDS}
