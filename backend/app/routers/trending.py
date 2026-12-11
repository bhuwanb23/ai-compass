"""Current Arena top models and documented historical risk records."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

from ..utils.arena_client import fetch_top_text_models_with_status

router = APIRouter(tags=["trending"])


@router.get("/trending")
async def trending(request: Request) -> dict[str, Any]:
    """Return top-ten upstream models and every Trust DB historical-risk row."""
    snapshot_meta: dict[str, Any] = {}
    try:
        top_models, snapshot_meta = await fetch_top_text_models_with_status(limit=10)
        upstream_status = snapshot_meta.get("status") or (
            "available" if top_models else "unavailable_or_empty"
        )
    except Exception:
        # Upstream failures should not prevent showing locally documented,
        # dated evidence records.
        top_models = []
        upstream_status = "unavailable_or_empty"

    trust_db = getattr(request.app.state, "trust_db", {})
    documented_risks = []
    if isinstance(trust_db, dict):
        for entry in trust_db.get("known_scams", []):
            if not isinstance(entry, dict):
                continue
            documented_risks.append(
                {
                    "app_name": entry.get("app_name"),
                    "record_id": entry.get("record_id"),
                    "risk_status": entry.get("current_status", "unknown"),
                    "historical_status": entry.get("historical_status"),
                    "evidence": entry.get("evidence", []),
                    "pattern_ids": entry.get("pattern_ids", []),
                    "notes": (
                        "Historical source-backed report; current app behavior/status is unknown."
                    ),
                }
            )

    upstream_meta = snapshot_meta.get("upstream") or {}
    snapshot_date = snapshot_meta.get("snapshot_date")
    if not top_models:
        top_models_note = (
            "No live text leaderboard rows were available from Arena. Empty data is not "
            "replaced with a stale snapshot."
        )
    elif snapshot_date:
        last_updated = upstream_meta.get("last_updated")
        top_models_note = (
            f"Upstream's current leaderboard is unavailable, so these are Arena's "
            f"dated snapshot rows for {snapshot_date}" 
            + (f" (upstream last updated: {last_updated})" if last_updated else "")
            + "; ranks/scores retain the upstream values."
        )
    else:
        top_models_note = (
            "Current rows returned by Arena; ranks/scores retain the upstream values."
        )

    return {
        "top_models": top_models,
        "top_models_status": upstream_status,
        "top_models_snapshot_date": snapshot_date,
        "top_models_last_updated": upstream_meta.get("last_updated"),
        "top_models_note": top_models_note,
        "documented_risks": documented_risks,
        "documented_risks_note": (
            "Dated historical records only; these entries do not establish the current status "
            "of similarly named apps."
        ),
    }
