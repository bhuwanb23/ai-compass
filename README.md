# 🧭 AI Compass

**Cut Through the AI Hype in 10 Seconds**

AI Compass is a consumer-facing first-pass guide for evaluating AI apps, tools, and models. It is designed to combine curated trust signals, subscription-pattern checks, privacy information, and benchmark context into a clear verdict and a safer alternative where the evidence supports one.

## Project status

**Phase 0 bootstrap is complete in this workspace.** The monorepo, Python/Node/Rust development environments, config scaffolds, health endpoint, and frontend skeleton have been smoke-tested. Later product phases are not implemented yet; no real LLM key is included.

## Repository layout

- `backend/` — FastAPI application, data, model code, and training scripts.
- `frontend/` — Vite + React client.
- `rust/` — PyO3/maturin extension skeleton.
- `docs/` — product spec, architecture, research, build tracker, and master plan.

## Local setup

### Python backend (Python 3.11 recommended)

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env            # Add a real LLM key only if/when needed
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The bootstrap health route is at `http://127.0.0.1:8000/api/health` when running locally. The backend virtual environment is ignored by Git.

### Frontend

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0
```

The Vite dev server proxies relative `/api` requests to the backend on port 8000. `frontend/.env.example` documents the API base URL. Browser code should use the relative API path rather than a browser-side `localhost` URL.

### Rust extension

Install Rust stable with rustup, activate the backend virtual environment, then:

```bash
python -m pip install 'maturin>=1.7,<2.0'
cd rust
maturin develop
cd ../backend
python -c "import compass_core; print('compass_core loaded')"
```

The Rust functions are Phase 0 placeholders. Their real scoring logic belongs to Phase 2.

## Secrets and environment files

Never commit real `.env` files, API keys, or credentials. Commit only `backend/.env.example` and `frontend/.env.example`. No real API key is included in this repository scaffold.

## Documentation

- [Master Build Plan](docs/MASTER_BUILD_PLAN.md)
- [Product & Technical Specification](docs/PROJECT_SPEC.md)
- [Technical Architecture](docs/ARCHITECTURE.md)
- [Research, Competition & Judging Notes](docs/RESEARCH_AND_JUDGING.md)
- [Build & Decision Tracker](docs/BUILD_TRACKER.md)
- [Phase 0 Bootstrap Notes](docs/PHASE0_NOTES.md)

Research claims, sample apps, sample prices/privacy values, API behavior, cost claims, and score estimates in the project notes require source/date verification before they are presented as facts.
