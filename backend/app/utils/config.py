"""Shared backend settings for AI Compass.

Lexical lists (hype/substance words, dark-pattern phrases, unexpected
permissions) live in the Rust extension (rust/src/lib.rs), the single
implementation used by the API and the training feature extractor. The
previous Python copies and unused classifier thresholds/labels were removed
as dead code; the settings below are the only live configuration.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    gemini_api_key: str = ""
    openai_api_key: str = ""
    env: str = "development"
    log_level: str = "info"
    allowed_origins: str = "http://localhost:5173"
    classifier_model_path: str = "app/ml/models/classifier.joblib"
    trust_db_path: str = "app/data/trust_db.json"
    privacy_db_path: str = "app/data/privacy_db.json"
    arena_api_base_url: str = "https://api.wulong.dev"

    model_config = SettingsConfigDict(
        env_file=BACKEND_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

# No module-level constants remain: previous KNOWN_FREE_TOOLS / HYPE_WORDS /
# VERDICT_LABELS / PRIVACY_RISK / ARENA_LEADERBOARD_ID copies were unused
# outside this file (verified by repository search) and have been removed.
