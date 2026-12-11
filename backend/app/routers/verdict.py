"""Evidence-first verdict endpoint; no combined score or classifier output."""
from __future__ import annotations

import asyncio
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator

from ..utils.llm_client import generate_explanation_with_source
from ..utils.privacy_db_loader import find_privacy_match, public_privacy_match
from ..utils.trust_db_loader import find_trust_match, public_trust_match

router = APIRouter(tags=["verdict"])


class VerdictRequest(BaseModel):
    """User-supplied text is analyzed in memory and is not persisted."""

    model_config = ConfigDict(str_strip_whitespace=True, populate_by_name=True)

    app_name: str = Field(
        min_length=1,
        max_length=200,
        validation_alias=AliasChoices("app_name", "query"),
    )
    description_text: str | None = Field(
        default=None,
        max_length=30_000,
        validation_alias=AliasChoices("description_text", "description"),
    )
    pricing_text: str | None = Field(default=None, max_length=15_000)
    app_category: str = Field(
        default="ai_chat",
        min_length=1,
        max_length=80,
        validation_alias=AliasChoices("app_category", "category"),
    )
    permissions: list[str] = Field(default_factory=list, max_length=100)

    @field_validator("app_name")
    @classmethod
    def app_name_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("app_name must not be blank")
        return value.strip()

    @field_validator("description_text", "pricing_text")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        return value

    @field_validator("permissions", mode="before")
    @classmethod
    def normalize_permissions(cls, value: Any) -> Any:
        return [] if value is None else value

    @field_validator("permissions")
    @classmethod
    def validate_permission_names(cls, values: list[str]) -> list[str]:
        cleaned = [permission.strip() for permission in values if permission.strip()]
        if any(len(permission) > 200 for permission in cleaned):
            raise ValueError("permission names must be 200 characters or fewer")
        return cleaned


def _unavailable_or_missing(
    *, input_supplied: bool, rust_module: Any, input_used: str, value_fields: dict[str, Any]
) -> dict[str, Any]:
    if not input_supplied:
        return {
            **value_fields,
            "status": "insufficient_input",
            "input_used": None,
        }
    if rust_module is None:
        return {
            **value_fields,
            "status": "unavailable",
            "input_used": input_used,
            "reason": "rust_module_not_loaded",
        }
    return {}


def _compute_rust_signals(
    payload: VerdictRequest, rust_module: Any
) -> dict[str, dict[str, Any]]:
    """Run each available Rust heuristic separately, preserving missingness."""
    buzzword = _unavailable_or_missing(
        input_supplied=bool(payload.description_text),
        rust_module=rust_module,
        input_used="description_text",
        value_fields={
            "value": None,
            "value_type": "bounded_lexical_heuristic_not_probability",
        },
    )
    if not buzzword:
        try:
            buzzword = {
                "value": float(rust_module.score_buzzword_density(payload.description_text)),
                "value_type": "bounded_lexical_heuristic_not_probability",
                "status": "computed",
                "input_used": "description_text",
            }
        except Exception as exc:
            buzzword = {
                "value": None,
                "value_type": "bounded_lexical_heuristic_not_probability",
                "status": "unavailable",
                "input_used": "description_text",
                "reason": f"rust_signal_error:{type(exc).__name__}",
            }

    pricing = _unavailable_or_missing(
        input_supplied=bool(payload.pricing_text),
        rust_module=rust_module,
        input_used="pricing_text",
        value_fields={"review_prompts": [], "review_prompt_count": None},
    )
    if not pricing:
        try:
            prompts = list(rust_module.detect_pricing_dark_patterns(payload.pricing_text))
            pricing = {
                "review_prompts": prompts,
                "review_prompt_count": len(prompts),
                "status": "computed",
                "input_used": "pricing_text",
            }
        except Exception as exc:
            pricing = {
                "review_prompts": [],
                "review_prompt_count": None,
                "status": "unavailable",
                "input_used": "pricing_text",
                "reason": f"rust_signal_error:{type(exc).__name__}",
            }

    permission = _unavailable_or_missing(
        input_supplied=bool(payload.permissions),
        rust_module=rust_module,
        input_used="permissions",
        value_fields={
            "value": None,
            "value_type": "flagged_unique_permission_ratio_not_probability",
            "review_flags": [],
            "method_note": (
                "This baseline expects comparable runtime permission names; Apple App Privacy "
                "category labels are not equivalent."
            ),
        },
    )
    if not permission:
        try:
            ratio, flags = rust_module.score_permission_anomaly(
                payload.app_category, payload.permissions
            )
            permission = {
                "value": float(ratio),
                "value_type": "flagged_unique_permission_ratio_not_probability",
                "review_flags": list(flags),
                "method_note": (
                    "This baseline expects comparable runtime permission names; Apple App Privacy "
                    "category labels are not equivalent."
                ),
                "status": "computed",
                "input_used": "permissions",
            }
        except Exception as exc:
            permission = {
                "value": None,
                "value_type": "flagged_unique_permission_ratio_not_probability",
                "review_flags": [],
                "method_note": (
                    "This baseline expects comparable runtime permission names; Apple App Privacy "
                    "category labels are not equivalent."
                ),
                "status": "unavailable",
                "input_used": "permissions",
                "reason": f"rust_signal_error:{type(exc).__name__}",
            }

    signals = {
        "buzzword_density": buzzword,
        "pricing_dark_patterns": pricing,
        "permission_anomaly": permission,
    }
    provenance_fields = {
        "buzzword_density": ["description_text"],
        "pricing_dark_patterns": ["pricing_text"],
        "permission_anomaly": ["app_category", "permissions"],
    }
    for name, signal in signals.items():
        signal["input_provenance"] = {
            "source": "user_request" if signal.get("input_used") else "not_supplied",
            "fields": provenance_fields[name],
        }
    return signals


def _overall_assessment(
    match: dict[str, Any], rust_signals: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    computed = sum(signal.get("status") == "computed" for signal in rust_signals.values())
    missing = len(rust_signals) - computed

    if match["found"] and match["match_type"] == "scam":
        value = "documented_risk"
        confidence = "historical_record_match"
        note = (
            "A dated source-backed historical risk record matched this name. It does not "
            "establish the current status of a similarly named app."
        )
    elif match["found"] and match["match_type"] == "legit":
        # This value documents an official product identity only; it is not a
        # safety or privacy conclusion. Risk status remains not assessed.
        value = "documented_legitimate"
        confidence = "identity_match_only"
        note = (
            "An official product identity matched the Trust DB; its risk status is not "
            "assessed. This is not a safety, privacy, or quality certification."
        )
    elif computed:
        value = "signals_only"
        confidence = "heuristic_only"
        note = (
            "No Trust DB entry matched. One or more inputs produced heuristic review "
            "signals; these signals are not findings of misconduct."
        )
    else:
        value = "insufficient_evidence"
        confidence = "none"
        note = (
            "There is no Trust DB match and no Rust signal could be computed. Add a "
            "description, pricing text, or a comparable permission list."
        )

    return {
        "value": value,
        "confidence": confidence,
        "signals_computed": computed,
        "signals_missing": missing,
        "note": note,
    }


@router.post("/verdict")
async def create_verdict(payload: VerdictRequest, request: Request) -> dict[str, Any]:
    """Return Trust DB evidence, individual Rust prompts, and cautious explanations."""
    trust_db = getattr(request.app.state, "trust_db", None)
    if not isinstance(trust_db, dict):
        raise HTTPException(status_code=500, detail="Trust DB is not loaded")

    trust_match = public_trust_match(find_trust_match(payload.app_name, trust_db))
    # Privacy profiles are descriptive evidence only; they never change the
    # overall assessment (a profile is not a safety/risk verdict).
    privacy_db = getattr(request.app.state, "privacy_db", None)
    privacy_profile = public_privacy_match(
        find_privacy_match(payload.app_name, privacy_db)
        if isinstance(privacy_db, dict)
        else None
    )
    rust_signals = _compute_rust_signals(
        payload, getattr(request.app.state, "rust_module", None)
    )
    verdict_data: dict[str, Any] = {
        "query": payload.app_name,
        "trust_db_match": trust_match,
        "privacy_profile": privacy_profile,
        "rust_signals": rust_signals,
        "classifier": {
            "status": "not_implemented",
            "note": "No classifier is trained or loaded; no probability or model score is produced.",
        },
        "wrapper_detector": {
            "status": "not_implemented",
            "note": "Semantic wrapper detection is not implemented; no similarity was computed.",
        },
        "overall_assessment": _overall_assessment(trust_match, rust_signals),
    }

    # The optional LLM sees only structured, computed evidence—not user-pasted
    # description or pricing text. Each mode independently falls back if needed.
    plain_result, technical_result = await asyncio.gather(
        asyncio.to_thread(generate_explanation_with_source, verdict_data, "plain"),
        asyncio.to_thread(generate_explanation_with_source, verdict_data, "technical"),
    )
    verdict_data["explanation"] = {
        "plain": {"text": plain_result[0], "source": plain_result[1]},
        "technical": {"text": technical_result[0], "source": technical_result[1]},
    }
    return verdict_data
