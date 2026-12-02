"""Small async client for the upstream Arena leaderboard endpoint."""
from __future__ import annotations

from typing import Any

import httpx

from .config import settings


def _leaderboard_urls() -> list[str]:
    base_url = settings.arena_api_base_url.rstrip("/")
    # The documented singular route has returned 404 in live checks. Try it
    # first for deployments that expose it, then the functioning plural index.
    return [
        f"{base_url}/leaderboard?name=text",
        f"{base_url}/leaderboards",
    ]


def _extract_rows(payload: Any, depth: int = 0) -> list[Any] | None:
    if depth > 4:
        return None
    if isinstance(payload, list):
        return payload
    if not isinstance(payload, dict):
        return None

    for key in ("leaderboard", "models", "data", "results", "entries"):
        value = payload.get(key)
        if isinstance(value, list):
            return value
        nested = _extract_rows(value, depth + 1)
        if nested is not None:
            return nested

    # Arena's current /leaderboards index may return metadata rather than rows.
    # Do not mistake an empty/missing index for text top models.
    groups = payload.get("leaderboards")
    if isinstance(groups, dict):
        text_groups = [
            value
            for key, value in groups.items()
            if "text" in str(key).casefold()
        ]
        for value in (text_groups or list(groups.values())):
            rows = _extract_rows(value, depth + 1)
            if rows is not None:
                return rows

    # Some versions return the group under an unrecognized top-level key.
    # Accept only data that demonstrably contains model-like rows.
    for key, value in payload.items():
        if key in {"updated_at", "timestamp", "date", "leaderboards"}:
            continue
        rows = _extract_rows(value, depth + 1)
        if rows is not None and rows:
            if "text" in str(key).casefold() or any(
                isinstance(row, dict)
                and any(field in row for field in ("model", "model_name", "name", "model_id"))
                for row in rows
            ):
                return rows
    return None


def _normalize_rows(rows: list[Any], limit: int) -> list[dict[str, Any]]:
    normalized: list[tuple[int, dict[str, Any]]] = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            continue
        name = (
            row.get("model")
            or row.get("model_name")
            or row.get("name")
            or row.get("model_id")
        )
        if not isinstance(name, str) or not name.strip():
            continue
        rank_value = row.get("rank", row.get("position"))
        try:
            rank = int(rank_value) if rank_value is not None else None
        except (TypeError, ValueError):
            rank = None
        normalized.append(
            (
                index,
                {
                    "rank": rank,
                    "model": name.strip(),
                    "score": row.get("score", row.get("rating", row.get("elo"))),
                    "provider": row.get("provider"),
                },
            )
        )

    # Preserve source order when Arena omits rank rather than inventing one.
    normalized.sort(
        key=lambda item: (
            item[1]["rank"] is None,
            item[1]["rank"] if item[1]["rank"] is not None else item[0],
        )
    )
    return [row for _, row in normalized[: max(0, limit)]]


async def fetch_top_text_models(limit: int = 10) -> list[dict[str, Any]]:
    """Fetch current text leaderboard rows, returning empty on upstream errors.

    No cached/stale models are substituted if the live service is unavailable.
    """
    timeout = httpx.Timeout(6.0, connect=3.0)
    empty_rows: list[Any] | None = None
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
        for url in _leaderboard_urls():
            try:
                response = await client.get(url)
                if response.status_code == 404:
                    continue
                response.raise_for_status()
                rows = _extract_rows(response.json())
                if rows is None:
                    continue
                if rows:
                    return _normalize_rows(rows, limit)
                empty_rows = rows
            except (httpx.HTTPError, ValueError):
                continue
    return _normalize_rows(empty_rows or [], limit)
