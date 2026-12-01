# Phase 0 Bootstrap Notes

This file records environment-specific outcomes and decisions made while bootstrapping Phase 0. Do not put credentials here.

## Initial host inspection

- Workspace: `/home/user`.
- Python initially available: 3.13.18; Python 3.11 was not initially on PATH.
- Node initially available: v20.20.2; npm 10.8.2.
- Git initially available: 2.47.3.
- Rust (`rustc`/`cargo`) and maturin were not initially found.
- No global Git author identity was configured.

## Repository and branch setup

- Project root: `/home/user/ai-compass`.
- Existing product docs were copied into `ai-compass/docs/`; this repo adds `MASTER_BUILD_PLAN.md` and `PHASE0_NOTES.md`.
- Git initialized on `main`; initial scaffold commit: `2b20b14` (`chore: bootstrap AI Compass monorepo`).
- Commit author was the neutral local identity `AI Compass Bootstrap <bootstrap@localhost>`; no personal identity was invented or written to Git config.
- `dev` branch was created and checked out. Feature branches are not yet needed.

## Python environment

- Installed `uv` in the user-local tool directory and Python 3.11.18 through uv.
- Created `backend/.venv`, installed the pinned requirements plus maturin, and generated `backend/requirements.lock`.
- Python import smoke test passed for FastAPI, HTTPX, scikit-learn, sentence-transformers, Polars, Pydantic Settings, and the Rust module.
- `backend/.venv` is ignored by Git and may not be retained in workspace snapshots. Recreate it from the README/requirements files on another machine.

## Node / shadcn setup

- Created a Vite React template with the current CLI: Vite 8.4.0 and React 19.3.1 (see `frontend/package-lock.json` for exact resolved dependencies).
- Added React Router, Axios, Tailwind v4, shadcn dependencies, Lucide, TanStack Table, and Recharts.
- Initialized shadcn with the Vite template, Radix base, CSS variables, and Nova preset. The current shadcn CLI flow did not match the older style/base-color prompts in the supplied notes.
- Added `jsconfig.json` and an `@` alias after the CLI's first initialization attempt reported it could not validate the alias.
- `npm run build` passes. `npm run lint` has one non-blocking Fast Refresh warning in the generated button file.
- Vite proxy uses relative `/api` paths and forwards to `127.0.0.1:8000`; the proxy was smoke-tested through the health route.

## Rust / maturin setup

- Rust stable 1.100.1, Cargo 1.100.1, and maturin 1.16.0 were installed for this sandbox. The Rust toolchain lives under the sandbox `.cache` path rather than in the Git repository.
- The first maturin build failed because `python-source = "."` requested a Python package directory that did not exist. Removed that setting for the extension-only PyO3 module; `maturin develop` then succeeded.
- `compass_core` imports from the backend venv. Its functions intentionally return placeholder values; real logic is Phase 2.

## Environment and secrets

- Tracked examples: `backend/.env.example` and `frontend/.env.example`.
- Local blank copies exist as `backend/.env` and `frontend/.env`; `.gitignore` excludes them.
- No real API key was supplied or saved. LLM requests are not usable until a key is configured locally.
- The frontend uses `VITE_API_BASE_URL=/api` so the dev proxy works. Backend risk thresholds are normalized (0.35 / 0.65); UI thresholds are percentages (35 / 65).

## Smoke tests passed

- `GET /api/health` — HTTP 200 from FastAPI TestClient and Uvicorn.
- `GET /api/health` through the Vite `/api` proxy — HTTP 200.
- `npm run build` — passed.
- `npm run lint` — zero errors; one warning described above.
- `maturin develop` and Python import/call smoke test — passed.
- `python -m json.tool` for both starter JSON files — passed.
