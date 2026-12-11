"""AI Compass evidence-first FastAPI prototype.

No classifier probability or MiniLM wrapper detector is loaded in Phase 4.
"""
from __future__ import annotations

import importlib
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .routers.compare import router as compare_router
from .routers.trending import router as trending_router
from .routers.verdict import router as verdict_router
from .utils.privacy_db_loader import load_privacy_db
from .utils.trust_db_loader import load_trust_db
from .utils.config import settings


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    """Load the evidence database and optional Rust extension once at startup."""
    try:
        application.state.trust_db = load_trust_db()
    except (FileNotFoundError, ValueError) as exc:
        # A missing/invalid Trust DB is a startup failure, not a reason to
        # return a fabricated empty database or ungrounded assessment.
        raise RuntimeError(f"AI Compass cannot start: {exc}") from exc

    try:
        application.state.privacy_db = load_privacy_db()
    except (FileNotFoundError, ValueError) as exc:
        raise RuntimeError(f"AI Compass cannot start: {exc}") from exc

    try:
        application.state.rust_module = importlib.import_module("compass_core")
        application.state.rust_module_status = "loaded"
    except Exception:
        # The service can still provide Trust DB evidence if the extension was
        # not built in the active environment.
        application.state.rust_module = None
        application.state.rust_module_status = "unavailable"
    yield


app = FastAPI(
    title="AI Compass API",
    version="0.1.0-prototype",
    description=(
        "Evidence-first AI tool assessment prototype. Trust DB records are "
        "date-scoped; Rust outputs are heuristic review signals, not a scam probability."
    ),
    lifespan=lifespan,
)

allowed_origins = [
    origin.strip()
    for origin in settings.allowed_origins.split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(verdict_router, prefix="/api")
app.include_router(compare_router, prefix="/api")
app.include_router(trending_router, prefix="/api")


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Keep FastAPI's 422 behavior while making malformed fields explicit."""
    return JSONResponse(
        status_code=422,
        content={"detail": "Invalid request body.", "errors": jsonable_encoder(exc.errors())},
    )


@app.get("/api/health", tags=["health"])
def health_check(request: Request) -> dict[str, Any]:
    """Report loaded evidence and implementation status without model claims."""
    trust_db = getattr(request.app.state, "trust_db", {})
    privacy_db = getattr(request.app.state, "privacy_db", {})
    scams = trust_db.get("known_scams", []) if isinstance(trust_db, dict) else []
    legit = trust_db.get("known_legit", []) if isinstance(trust_db, dict) else []
    profiles = privacy_db.get("profiles", []) if isinstance(privacy_db, dict) else []
    return {
        "status": "ok",
        "trust_db_entries": len(scams) + len(legit),
        "privacy_db_entries": len(profiles),
        "rust_module": getattr(request.app.state, "rust_module_status", "unavailable"),
        "classifier": "not_implemented",
        "wrapper_detector": "not_implemented",
    }
