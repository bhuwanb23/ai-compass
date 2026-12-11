"""Small async client for the upstream Arena leaderboard endpoint.

Upstream history (verified live 2026-12-11): the service moved under
``/arena-ai-leaderboards/v1/`` on https://api.wulong.dev, and its undated
lookups currently fail -- ``GET /leaderboard?name=text`` returns 404
("Leaderboard not found: text") and the ``/leaderboards`` index reports an
empty latest snapshot -- while dated queries (e.g. ``date=2026-10-01``)
still return real rows with ``meta.last_updated``. So the client tries, in
order: the undated leaderboard (fresh when it works), the snapshot date
advertised by the index, then progressively older dated snapshots. Results
are labelled honestly: undated rows are "available", dated rows are
"dated_snapshot" with their date -- never presented as live ranks. No rows
are invented or substituted from a bundled cache; on total failure the
caller degrades to an empty list. Successful lookups are cached in-process
for one hour so repeated /trending calls stay fast.
"""
from __future__ import annotations

import asyncio
import ssl
import time
from datetime import date, timedelta
from typing import Any

import httpx

from .config import settings

_CACHE_TTL_SECONDS = 3600.0
_CACHE: dict[str, Any] = {"expires_at": 0.0, "rows": [], "meta": {}}
# Probe weekly snapshots going back this many days from the index date,
# concurrently, and take the newest that serves rows. Weekly (not sparse
# offsets) because usable snapshots are irregularly spaced upstream:
# verified working dates include 2026-08-05, 2026-09-01, 2026-09-19 and
# 2026-10-01, while everything from mid-October 2026 on 404s.
_PROBE_WEEKS = 13


def _ssl_context() -> ssl.SSLContext:
    """Context combining the OS trust store with the certifi Mozilla bundle.

    httpx's default (certifi only) fails behind corporate TLS-inspection
    proxies whose CA is installed in the OS store but not in certifi's
    bundle; the OS default context alone can be empty in slim containers.
    Loading both keeps verification on in both environments.
    """
    context = ssl.create_default_context()
    try:
        import certifi

        context.load_verify_locations(cafile=certifi.where())
    except Exception:
        pass
    return context


def _v1_base() -> str:
    base = settings.arena_api_base_url.rstrip("/")
    if base.endswith("/arena-ai-leaderboards/v1"):
        return base
    return f"{base}/arena-ai-leaderboards/v1"


def _dated_probe_dates(anchor: date) -> list[date]:
    return [anchor - timedelta(days=7 * week) for week in range(_PROBE_WEEKS)]


def _parse_date(value: Any) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None


def _extract_rows(payload: Any, depth: int = 0) -> list[Any] | None:
    if depth > 4:
        return None
    if isinstance(payload, list):
        return payload
    if not isinstance(payload, dict):
        return None

    for key in ("models", "leaderboard", "data", "results", "entries"):
        value = payload.get(key)
        if isinstance(value, list):
            return value
        nested = _extract_rows(value, depth + 1)
        if nested is not None:
            return nested

    # Arena's /leaderboards index may return metadata rather than rows.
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
                    "provider": row.get("provider") or row.get("vendor"),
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


def _meta_from_payload(payload: Any) -> dict[str, Any]:
    meta = payload.get("meta") if isinstance(payload, dict) else None
    if not isinstance(meta, dict):
        return {}
    return {
        "last_updated": meta.get("last_updated"),
        "fetched_at": meta.get("fetched_at"),
        "source_url": meta.get("source_url"),
        "model_count": meta.get("model_count"),
    }


async def _get_json(
    client: httpx.AsyncClient, url: str
) -> tuple[int, Any]:
    """Return (status, parsed JSON or None); never raises for HTTP errors."""
    try:
        response = await client.get(url)
    except httpx.HTTPError:
        return 0, None
    if response.status_code != 200:
        return response.status_code, None
    try:
        return 200, response.json()
    except ValueError:
        return 200, None


async def fetch_top_text_models_with_status(
    limit: int = 10,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Fetch text leaderboard rows plus provenance metadata.

    ``meta["status"]`` is "available" (undated/upstream-current rows),
    "dated_snapshot" (rows from a dated snapshot; meta carries the
    snapshot_date and upstream last_updated), or "unavailable_or_empty".
    Returns an empty list -- never invented rows -- when nothing is usable.
    """
    cached_rows: list[dict[str, Any]] = _CACHE.get("rows") or []
    if cached_rows and time.monotonic() < float(_CACHE.get("expires_at") or 0):
        return cached_rows[: max(0, limit)], dict(_CACHE.get("meta") or {})

    base = _v1_base()
    timeout = httpx.Timeout(4.0, connect=2.0)
    async with httpx.AsyncClient(
        timeout=timeout, follow_redirects=True, verify=_ssl_context()
    ) as client:
        # 1) Undated leaderboard: freshest when upstream serves it.
        _status, payload = await _get_json(
            client, f"{base}/leaderboard?name=text"
        )
        rows = _extract_rows(payload)
        if rows:
            normalized = _normalize_rows(rows, limit)
            if normalized:
                meta = {
                    "status": "available",
                    "snapshot_date": None,
                    "upstream": _meta_from_payload(payload),
                }
                _store_cache(normalized, meta)
                return normalized, meta

        # 2) Index advertises the latest snapshot date; probe it and weekly
        #    snapshots going back ~3 months, concurrently (upstream's newest
        #    snapshots are currently broken/empty while older dated ones
        #    still serve), and take the newest date that returns rows.
        _status, index_payload = await _get_json(client, f"{base}/leaderboards")
        anchor = None
        if isinstance(index_payload, dict):
            anchor = _parse_date(index_payload.get("date"))
        if anchor is None:
            anchor = date.today()

        probe_dates = _dated_probe_dates(anchor)
        payloads = await asyncio.gather(
            *(
                _get_json(
                    client, f"{base}/leaderboard?name=text&date={probe.isoformat()}"
                )
                for probe in probe_dates
            )
        )
        for probe, (_status, payload) in zip(probe_dates, payloads):
            rows = _extract_rows(payload)
            if not rows:
                continue
            normalized = _normalize_rows(rows, limit)
            if not normalized:
                continue
            meta = {
                "status": "dated_snapshot",
                "snapshot_date": probe.isoformat(),
                "upstream": _meta_from_payload(payload),
            }
            _store_cache(normalized, meta)
            return normalized, meta

    return [], {"status": "unavailable_or_empty", "snapshot_date": None, "upstream": {}}


def _store_cache(rows: list[dict[str, Any]], meta: dict[str, Any]) -> None:
    _CACHE["rows"] = rows
    _CACHE["meta"] = meta
    _CACHE["expires_at"] = time.monotonic() + _CACHE_TTL_SECONDS


async def fetch_top_text_models(limit: int = 10) -> list[dict[str, Any]]:
    """Fetch current text leaderboard rows, returning empty on upstream errors.

    No cached/stale models are substituted if the live service is
    unavailable (dated snapshots, when used, are labelled as such by
    fetch_top_text_models_with_status and the trending router).
    """
    rows, _meta = await fetch_top_text_models_with_status(limit=limit)
    return rows
