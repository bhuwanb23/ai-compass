"""FastAPI bootstrap app. Product routes are added in Phase 4."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.utils.config import settings

app = FastAPI(title="AI Compass API", version="0.1.0")

allowed_origins = [
    origin.strip()
    for origin in settings.allowed_origins.split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/api/health", tags=["health"])
def health_check() -> dict[str, str | bool]:
    """Minimal bootstrap check; model readiness is implemented in Phase 4."""
    return {"status": "ok", "models_loaded": False}
