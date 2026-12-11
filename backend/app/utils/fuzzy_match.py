"""Shared fuzzy entity matching for the Trust DB and Privacy DB loaders.

Both databases use the same conservative policy: an exact name/alias match
wins, otherwise the RapidFuzz score (WRatio capped by token-set ratio) must
be strictly above the caller's threshold *and* share at least one
informative (non-generic) token, or a one-character-class typo of one, so a
shared category word such as "assistant" cannot associate unrelated
products.
"""
from __future__ import annotations

import re
from typing import Any, Iterable, Mapping

from rapidfuzz import fuzz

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


def informative_name_tokens(value: str) -> set[str]:
    """Strip generic product-category words used by many unrelated listings."""
    return {
        token
        for token in re.findall(r"[a-z0-9]+", value.casefold())
        if token not in _GENERIC_NAME_TOKENS and not token.isdigit()
    }


def has_informative_token_overlap(query: str, candidate: str) -> bool:
    """Require a distinctive name token for fuzzy matches, not category words."""
    query_tokens = informative_name_tokens(query)
    candidate_tokens = informative_name_tokens(candidate)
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


def candidate_names(entry: Mapping[str, Any], canonical_key: str) -> list[str]:
    """Return the canonical name and explicit aliases for a DB entry.

    De-duplicated case-insensitively, order preserved, blanks skipped. The
    Trust DB uses both ``aliases`` and the older singular ``alias`` key; a
    string alias value is treated as a single alias.
    """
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


def fuzzy_score(query: str, candidate: str) -> float:
    """WRatio capped by token-set ratio (guards short fragments in long names)."""
    return min(
        float(fuzz.WRatio(query, candidate)),
        float(fuzz.token_set_ratio(query, candidate)),
    )


def best_fuzzy_match(
    query: str, candidates: Iterable[str]
) -> tuple[float, int, str] | None:
    """Return ``(score, exact, candidate)`` for the best admissible candidate.

    Non-exact candidates must pass the informative-token guard. The caller
    applies its own strict threshold to the returned score.
    """
    best: tuple[float, int, str] | None = None
    normalized_query = query.strip()
    for candidate in candidates:
        exact = int(normalized_query.casefold() == candidate.casefold())
        if not exact and not has_informative_token_overlap(normalized_query, candidate):
            continue
        score = fuzzy_score(normalized_query, candidate)
        if best is None or (score, exact) > (best[0], best[1]):
            best = (score, exact, candidate)
    return best
