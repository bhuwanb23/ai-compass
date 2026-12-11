"""Name-only Trust/Privacy DB comparison; no classifier or signal score."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator

from ..utils.privacy_db_loader import find_privacy_match, public_privacy_match
from ..utils.trust_db_loader import find_trust_match, public_trust_match

router = APIRouter(tags=["compare"])


class CompareRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, populate_by_name=True)

    app_names: list[str] = Field(
        min_length=2,
        max_length=3,
        validation_alias=AliasChoices("app_names", "tools", "names"),
    )

    @field_validator("app_names")
    @classmethod
    def validate_names(cls, names: list[str]) -> list[str]:
        cleaned = [name.strip() for name in names]
        if any(not name for name in cleaned):
            raise ValueError("app_names cannot contain blank values")
        if any(len(name) > 200 for name in cleaned):
            raise ValueError("app names must be 200 characters or fewer")
        if len({name.casefold() for name in cleaned}) != len(cleaned):
            raise ValueError("app_names must be distinct")
        return cleaned


@router.post("/compare")
def compare_apps(payload: CompareRequest, request: Request) -> dict[str, Any]:
    """Look up two or three names independently in the Trust DB."""
    trust_db = getattr(request.app.state, "trust_db", None)
    if not isinstance(trust_db, dict):
        raise HTTPException(status_code=500, detail="Trust DB is not loaded")
    privacy_db = getattr(request.app.state, "privacy_db", None)
    results = []
    for name in payload.app_names:
        match = find_trust_match(name, trust_db)
        privacy = (
            find_privacy_match(name, privacy_db)
            if isinstance(privacy_db, dict)
            else None
        )
        results.append(
            {
                "query": name,
                "trust_db_match": public_trust_match(match),
                "privacy_profile": public_privacy_match(privacy),
            }
        )
    return {
        "results": results,
        "scope": (
            "Trust DB and Privacy DB name/alias lookup only; "
            "no Rust signals or classifier score computed."
        ),
    }
