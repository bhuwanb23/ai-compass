# AI Compass backend image. Build from the REPO ROOT (context needs both
# backend/ and rust/):
#   docker build -f backend/Dockerfile -t ai-compass-backend .
# NOTE: authored 2026-12-11 but NOT build-tested locally (no Docker CLI on
# the authoring machine). CI builds this image on every push
# (.github/workflows/ci.yml, docker job) -- treat the first CI build as the
# real verification.
FROM python:3.13-slim AS builder

RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# Rust toolchain (minimal profile: only what's needed for maturin develop)
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \
    | sh -s -- -y --profile minimal --default-toolchain stable

ENV PATH="/root/.cargo/bin:${PATH}" \
    VIRTUAL_ENV=/opt/venv

RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir -U pip

COPY backend/requirements.txt /tmp/requirements.txt
RUN /opt/venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt maturin

COPY rust/ /app/rust/
RUN cd /app/rust && VIRTUAL_ENV=/opt/venv /opt/venv/bin/maturin develop --release

FROM python:3.13-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates \
 && rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/venv /opt/venv
COPY backend/ /app/backend/

ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONPATH=/app \
    PYTHONUNBUFFERED=1

WORKDIR /app/backend
EXPOSE 8000

# $PORT honored for platforms (Railway/Render) that inject it; 8000 locally.
CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
