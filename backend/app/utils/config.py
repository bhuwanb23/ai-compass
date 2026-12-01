"""Shared backend settings and constants for AI Compass.

Risk thresholds are represented as 0.0–1.0 probabilities here. The UI may
render the same values as percentages (for example, 0.65 → 65/100).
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
    scam_threshold: float = 0.65
    caution_threshold: float = 0.35
    wrapper_similarity_threshold: float = 0.85
    hype_rank_drop_threshold: int = 15
    arena_api_base_url: str = "https://api.wulong.dev"

    model_config = SettingsConfigDict(
        env_file=BACKEND_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

# Curated candidate alternatives; database coverage will be added in Phase 1.
KNOWN_FREE_TOOLS = [
    "ChatGPT free tier",
    "Claude free tier",
    "Gemini free tier",
    "Microsoft Copilot",
    "Meta AI",
    "Perplexity free",
    "HuggingChat",
    "Mistral Le Chat",
]

HYPE_WORDS = [
    "revolutionary", "world-class", "unprecedented", "game-changing",
    "10x", "100x", "best-in-class", "state-of-the-art", "AGI",
    "sentient", "conscious", "beats GPT-4", "surpasses ChatGPT",
    "unlimited", "smartest", "most advanced", "next-gen",
]

SUBSTANCE_WORDS = [
    "benchmark", "accuracy", "latency", "tokens", "context window",
    "fine-tuned", "evaluation", "MMLU", "HumanEval", "open source",
    "parameters", "dataset", "reproducible", "peer-reviewed",
]

DARK_PATTERN_PHRASES = [
    "per week",
    "billed weekly",
    "free trial",
    "cancel anytime",
    "limited time",
    "offer expires",
    "upgrade now",
    "unlock full access",
]

# Candidate warning signals for a general AI chat listing; verify per app/category.
CHAT_APP_UNEXPECTED_PERMISSIONS = [
    "READ_CONTACTS",
    "ACCESS_FINE_LOCATION",
    "READ_CALL_LOG",
    "CAMERA",
    "READ_SMS",
    "RECORD_AUDIO",
    "WRITE_EXTERNAL_STORAGE",
    "ACCESS_BACKGROUND_LOCATION",
]

VERDICT_LABELS = {
    "legit": "Looks Legitimate",
    "caution": "Proceed with Caution",
    "avoid": "Likely Scam / Fleeceware",
}

PRIVACY_RISK = {
    "low": "🟢",
    "medium": "🟡",
    "high": "🔴",
}

ARENA_LEADERBOARD_ID = "latest"
