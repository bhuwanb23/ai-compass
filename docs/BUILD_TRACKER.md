# AI Compass — Build & Decision Tracker

**Updated:** 2026-12-01

**Workspace repository:** `/home/user/ai-compass`

**Current focus:** Phase 0 — Project Bootstrap. Phase 0 checks passed in this workspace; Phase 1–9 remain unstarted.

## Phase 0 status

| Item | Status | Evidence / notes |
|---|---|---|
| 0.1 Monorepo skeleton | Complete | Backend, frontend, Rust, and docs folders/files created under `ai-compass/`. Existing product docs copied into the repo. |
| 0.2 Git + ignore + branches | Complete | Initial commit `2b20b14` on `main`; `dev` branch created and checked out. Bootstrap commit used a neutral project identity, not the user's identity. |
| 0.3 Python environment | Complete | Python 3.11.18 venv; pinned requirements and maturin installed; import smoke test passed; `requirements.lock` generated. |
| 0.4 Node environment | Complete | Node 20.20.2 / npm 10.8.2; Vite 8.4.0 + React project; dependencies and shadcn initialized; production build passed. Lint has one non-blocking warning. |
| 0.5 Rust + maturin | Complete in this workspace | Rust 1.100.1 / Cargo 1.100.1 and maturin 1.16.0; `maturin develop` built the PyO3 module and import/call smoke test passed. Toolchain is in a sandbox cache, not in the repository. |
| 0.6 Environment examples | Complete with credentials intentionally unset | Backend/frontend `.env.example` and ignored local blank `.env` files exist. No Gemini/OpenAI key was supplied. |
| 0.7 Shared configuration | Complete | `config.py`, frontend constants, threshold semantics, and imports verified. |

## Verification results

- `python3.11` was not initially on PATH; Python 3.11.18 was installed via `uv` and used for `backend/.venv`.
- Backend dependency imports passed for FastAPI, HTTPX, scikit-learn, sentence-transformers, Polars, and Pydantic Settings.
- FastAPI `GET /api/health` returned HTTP 200 using both the test client and Uvicorn.
- Both starter JSON files parse successfully.
- `maturin develop` compiled `compass_core`; the three Phase 0 placeholder functions import and return their placeholder values.
- Frontend `npm run build` passed. `npm run lint` reported one non-blocking `react(only-export-components)` warning in the generated shadcn button component; zero errors.
- Frontend document returned HTTP 200; `/api/health` also returned HTTP 200 through the Vite proxy.
- Vite and Uvicorn are running as workspace previews on ports 5173 and 8000.
- `.env` files are ignored; `.env.example` files are not ignored. No secret is committed.

## Important setup decisions

- `pydantic-settings` is included because the shared settings module imports it; duplicate `httpx` was removed from the supplied requirements list.
- Backend risk thresholds use probabilities from 0.0–1.0. The frontend displays equivalent percentages (for example, 0.65 → 65/100). Canonical API verdict values are `legit`, `caution`, and `avoid`.
- Frontend requests use relative `/api` URLs so Vite can proxy them to the backend; the browser does not call localhost directly.
- The sample `.env` files contain blank credentials. Configure a real key locally only if/when the LLM phase is reached.
- The initial maturin build exposed that `python-source = "."` expected a Python package directory; that setting was removed from the extension-only Rust project, after which the build passed.
- Python virtualenv, `node_modules`, Rust `target`, and sandbox-installed toolchains/caches are generated or environment-specific; recreate them on another machine using the README.
- Rust functions and API routers are scaffolding only. No classifier, RAG pipeline, comparison, trending, or LLM business logic is implemented yet.

## Remaining phases

The current phase sequence and acceptance items are in [`MASTER_BUILD_PLAN.md`](MASTER_BUILD_PLAN.md). Phase 1 (data foundation) is next. Research figures and sample product/privacy records remain unverified until a later data phase.
