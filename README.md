# 🧭 AI Compass

**Cut Through the AI Hype in 10 Seconds**

AI Compass is a consumer-facing first-pass guide for evaluating AI apps, tools, and models. It is designed to combine curated trust signals, subscription-pattern checks, privacy information, and benchmark context into a clear verdict and a safer alternative where the evidence supports one.

## Project status

**The evidence-first Phase 4 backend and Phase 5 React frontend prototypes are implemented.** Phase 1 contains 20 evidence observations but 0 complete binary-labeled training rows. Phase 2's Rust heuristics are implemented; Phase 3 is closed without training. The API and UI expose Trust DB matches, separate heuristic review signals, comparison, trending, and optional Gemini explanations. Classifier training and wrapper detection remain unimplemented, and no real LLM key is included.

## Repository layout

- `backend/` — FastAPI application, data, model code, and training scripts.
- `frontend/` — Vite + React client.
- `rust/` — PyO3/maturin extension skeleton.
- `docs/` — product spec, architecture, research, build tracker, and master plan.

## Local setup

### Python backend (Python 3.13 verified; requires >=3.11)

```bash
cd backend
python3.13 -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -r requirements.txt maturin
cp .env.example .env            # Add a real LLM key only if/when needed
# then build the Rust extension (see Rust section below), then:
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Run the test suite from the **repo root** (tests import `backend.*`; `pytest.ini` puts the root on `sys.path`):

```bash
python -m pytest backend/tests -q   # 62 tests
```

The health route is at `http://127.0.0.1:8000/api/health` when running locally. The API also provides `POST /api/verdict`, `POST /api/compare`, and `GET /api/trending`; interactive documentation is at `/docs`. Startup fails if the Trust DB or Privacy DB is absent or invalid. The backend virtual environment is ignored by Git. Trending serves Arena rows only when upstream provides them — currently as a labelled dated snapshot (see `docs/CURRENT_STATUS.md` B5), never as invented live ranks.

### Docker (optional single-host)

```bash
docker compose up --build   # from repo root: frontend :5173, backend :8000
```

Images are built from the repo root (`backend/Dockerfile` builds the Rust extension via maturin; `frontend/Dockerfile` serves the built SPA via nginx with an `/api` proxy). For split hosting, deploy `backend/Dockerfile` anywhere that honors `$PORT` and set `VITE_API_BASE_URL` on the frontend build to the backend origin. CI (`.github/workflows/ci.yml`) runs tests, validators, `cargo test`, frontend build/lint, and both image builds on every push.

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

The Rust extension exposes three heuristic functions: buzzword density, pricing-text review prompts, and permission review ratio. Build it with `maturin develop` (activate the venv or set `VIRTUAL_ENV` to it) to enable these separate API signals. They are not probabilities or findings; when the extension is unavailable the API degrades to Trust DB evidence and marks supplied-input signals unavailable. On Windows with the Microsoft Store Python, `cargo test` may fail to launch the test binary (DLL load blocked) even though the build succeeds — use a python.org install there; CI runs `cargo test` on ubuntu.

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
