"""Load and query the source-backed Trust DB.

Matches are identity/evidence lookups, not current safety classifications.
Historical risk records remain date-scoped and current_status=unknown; official
product identities remain risk_status=not_assessed.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Mapping

from rapidfuzz import fuzz

from .config import BACKEND_ROOT, settings

DEFAULT_MATCH_THRESHOLD = 80.0
_GENERIC_NAME_TOKENS = frozenset(
    {
        "ai",
        "app",
        "apps",
        "assistant",
        "bot",
        "chat",
        "chatbot",
        "model",
        "models",
        "mobile",
        "official",
        "the",
        "tool",
        "tools",
    }
)


def _informative_name_tokens(value: str) -> set[str]:
    """Strip generic product-category words used by many unrelated listings."""
    return {
        token
        for token in re.findall(r"[a-z0-9]+", value.casefold())
        if token not in _GENERIC_NAME_TOKENS and not token.isdigit()
    }


def _has_informative_token_overlap(query: str, candidate: str) -> bool:
    """Require a distinctive name token for fuzzy matches, not category words."""
    query_tokens = _informative_name_tokens(query)
    candidate_tokens = _informative_name_tokens(candidate)
    if query_tokens & candidate_tokens:
        return True

    # Permit a one-character typo in a distinctive token without allowing a
    # shared generic term such as "assistant" to associate unrelated products.
    return any(
        len(query_token) >= 4
        and len(candidate_token) >= 4
        and fuzz.ratio(query_token, candidate_token) >= 90
        for query_token in query_tokens
        for candidate_token in candidate_tokens
    )


def trust_db_path(path: str | Path | None = None) -> Path:
    """Resolve the configured Trust DB path relative to the backend root."""
    configured = Path(path) if path is not None else Path(settings.trust_db_path)
    if not configured.is_absolute():
        configured = BACKEND_ROOT / configured
    return configured.resolve()


def load_trust_db(path: str | Path | None = None) -> dict[str, Any]:
    """Read the Trust DB and validate the collections needed by the API."""
    source = trust_db_path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Trust DB file not found: {source}")
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read Trust DB at {source}: {exc}") from exc

    if not isinstance(payload, dict):
        raise ValueError(f"Trust DB at {source} must contain a JSON object")
    for key in ("known_scams", "known_legit"):
        if not isinstance(payload.get(key), list):
            raise ValueError(f"Trust DB at {source} must contain a '{key}' list")
    return payload


def _candidate_names(entry: Mapping[str, Any], collection: str) -> list[str]:
    """Return the canonical name and explicit aliases for either DB schema."""
    canonical_key = "app_name" if collection == "known_scams" else "product_name"
    values: list[Any] = [entry.get(canonical_key), entry.get("name")]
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


def _entry_notes(entry: Mapping[str, Any], collection: str) -> str:
    raw_notes = entry.get("notes", [])
    notes: list[str] = []
    if isinstance(raw_notes, str):
        notes.append(raw_notes)
    elif isinstance(raw_notes, list):
        notes.extend(str(note) for note in raw_notes if note)

    if collection == "known_scams":
        historical_status = entry.get("historical_status") or "historical report"
        notes.append(
            f"Historical source-backed record ({historical_status}); current status is unknown. "
            f"Reported terms: {entry.get('observed_terms_as_reported') or 'not specified.'}"
        )
    else:
        notes.append(
            "Official product identity/source confirmed only; risk_status is "
            f"{entry.get('risk_status', 'unknown')}. This is not a safety, privacy, or quality certification."
        )
    return " ".join(note.strip() for note in notes if note and note.strip())


def _evidence_sources(entry: Mapping[str, Any], collection: str) -> list[str]:
    if collection == "known_scams":
        evidence = entry.get("evidence", [])
        if not isinstance(evidence, list):
            return []
        sources: list[str] = []
        for item in evidence:
            if not isinstance(item, dict):
                continue
            title = item.get("source_title")
            url = item.get("source_url")
            date = item.get("published_at") or item.get("checked_at")
            if title or url:
                parts = [str(title)] if title else []
                if date:
                    parts.append(str(date))
                if url:
                    parts.append(str(url))
                sources.append(" — ".join(parts))
        return sources

    url = entry.get("official_source_url")
    title = entry.get("source_title")
    checked_at = entry.get("checked_at")
    parts = [str(title)] if title else []
    if checked_at:
        parts.append(str(checked_at))
    if url:
        parts.append(str(url))
    return [" — ".join(parts)] if parts else []


def _scam_types(entry: Mapping[str, Any], trust_db: Mapping[str, Any]) -> list[str]:
    taxonomy = trust_db.get("dark_pattern_taxonomy", [])
    if not isinstance(taxonomy, list):
        taxonomy = []
    labels = {
        item.get("id"): item.get("label")
        for item in taxonomy
        if isinstance(item, dict) and item.get("id") and item.get("label")
    }
    pattern_ids = entry.get("pattern_ids", [])
    if not isinstance(pattern_ids, list):
        return []
    return [
        f"{pattern_id}: {labels[pattern_id]}" if pattern_id in labels else str(pattern_id)
        for pattern_id in pattern_ids
    ]


def find_trust_match(
    query: str,
    trust_db: Mapping[str, Any],
    threshold: float = DEFAULT_MATCH_THRESHOLD,
) -> dict[str, Any] | None:
    """Return the best name/alias match only when its score is strictly >80.

    RapidFuzz's WRatio handles common spacing/word-order differences while
    retaining the strict cutoff. Non-exact matches also need at least one
    informative token overlap so a generic term such as "assistant" cannot
    associate unrelated products. An 80-point near-match is not enough to
    associate the official ChatGPT name with the historical "Chat GBT" record.
    """
    if not isinstance(query, str) or not query.strip():
        return None

    best: tuple[float, int, str, Mapping[str, Any], str] | None = None
    normalized_query = query.strip()
    for collection in ("known_scams", "known_legit"):
        entries = trust_db.get(collection, [])
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if not isinstance(entry, Mapping):
                continue
            canonical_key = "app_name" if collection == "known_scams" else "product_name"
            canonical = entry.get(canonical_key) or entry.get("name")
            if not isinstance(canonical, str) or not canonical.strip():
                continue
            for candidate in _candidate_names(entry, collection):
                exact = int(normalized_query.casefold() == candidate.casefold())
                # Fuzzy string/token-set scores can still overrate a single
                # generic category word (e.g. "Unknown Assistant" vs "GAI
                # Assistant"). Require an informative token overlap for
                # non-exact matches while retaining exact aliases and distinct
                # names such as "Genie".
                if not exact and not _has_informative_token_overlap(
                    normalized_query, candidate
                ):
                    continue

                # WRatio supports common abbreviations/typos but can overrate a
                # short shared fragment in a long listing alias. Cap it by token
                # overlap as a second, numeric safeguard.
                score = min(
                    float(fuzz.WRatio(normalized_query, candidate)),
                    float(fuzz.token_set_ratio(normalized_query, candidate)),
                )
                current = (score, exact, candidate, entry, collection)
                if best is None or (score, exact) > (best[0], best[1]):
                    best = current

    # The spec described a cutoff above 80 and explicitly said to return no
    # match below it. We use strict >80 so a borderline score of exactly 80 is
    # not enough to make an identity/risk association.
    if best is None or best[0] <= threshold:
        return None

    score, _exact, matched_term, entry, collection = best
    match_type = "scam" if collection == "known_scams" else "legit"
    canonical_key = "app_name" if collection == "known_scams" else "product_name"
    canonical_name = entry.get(canonical_key) or entry.get("name")
    return {
        "found": True,
        "match_name": str(canonical_name),
        "match_type": match_type,
        "group_type": collection,
        "match_score": round(score, 2),
        "evidence_sources": _evidence_sources(entry, collection),
        "scam_types": _scam_types(entry, trust_db) if collection == "known_scams" else [],
        "notes": _entry_notes(entry, collection),
        "record_id": entry.get("record_id", entry.get("product_id")),
        "matched_term": matched_term,
        "risk_status": entry.get("current_status", entry.get("risk_status")),
    }


def empty_trust_match() -> dict[str, Any]:
    """Return the stable no-match shape used by verdict and compare routes."""
    return {
        "found": False,
        "match_name": None,
        "match_type": None,
        "group_type": None,
        "match_score": None,
        "risk_status": None,
        "evidence_sources": [],
        "scam_types": [],
        "notes": None,
    }


def public_trust_match(result: Mapping[str, Any] | None) -> dict[str, Any]:
    """Strip internal fields from a matcher result for API serialization."""
    if result is None:
        return empty_trust_match()
    return {
        key: result.get(key)
        for key in (
            "found",
            "match_name",
            "match_type",
            "group_type",
            "match_score",
            "risk_status",
            "evidence_sources",
            "scam_types",
            "notes",
        )
    }
