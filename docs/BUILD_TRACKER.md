# AI Compass — Build & Decision Tracker

**Updated:** 2026-12-01

**Workspace repository:** `/home/user/ai-compass`

**Current focus:** Phase 1 evidence collection. Phase 2 is complete and re-verified (9 Rust tests, 9 extension smoke tests); the Phase 3.1 extractor and a partial seed are in place, but there are no `0`-label records, so model training/evaluation has not started.

## Phase 0 status

| Item | Status | Evidence / notes |
|---|---|---|
| 0.1 Monorepo skeleton | Complete | Backend, frontend, Rust, and docs folders/files created under `ai-compass/`. Existing product docs copied into the repo. |
| 0.2 Git + ignore + branches | Complete | Baseline commit `f9f34ea` on `dev`; `main` was fast-forwarded. Bootstrap commit used a neutral project identity, not the user's identity. |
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
- Phase 2 replaced the Rust placeholders with three implemented PyO3 functions; Rust unit tests and Python extension smoke tests pass (details below).
- Frontend `npm run build` passed. `npm run lint` reported one non-blocking `react(only-export-components)` warning in the generated shadcn button component; zero errors.
- Frontend document returned HTTP 200; `/api/health` also returned HTTP 200 through the Vite proxy.
- At the Phase 0 check, the frontend document and `/api/health` returned HTTP 200 through the local preview/proxy setup; current background-process liveness is not asserted by this tracker.
- `.env` files are ignored; `.env.example` files are not ignored. No secret is committed.

## Important setup decisions

- `pydantic-settings` is included because the shared settings module imports it; duplicate `httpx` was removed from the supplied requirements list.
- Backend risk thresholds use probabilities from 0.0–1.0. The frontend displays equivalent percentages (for example, 0.65 → 65/100). Canonical API verdict values are `legit`, `caution`, and `avoid`.
- Frontend requests use relative `/api` URLs so Vite can proxy them to the backend; the browser does not call localhost directly.
- The sample `.env` files contain blank credentials. Configure a real key locally only if/when the LLM phase is reached.
- The initial maturin build exposed that `python-source = "."` expected a Python package directory; that setting was removed from the extension-only Rust project, after which the build passed.
- Python virtualenv, `node_modules`, Rust `target`, and sandbox-installed toolchains/caches are generated or environment-specific; recreate them on another machine using the README.
- The Rust core functions are implemented; API routers remain scaffolding. No classifier, RAG pipeline, comparison, trending, or LLM business logic is implemented yet.

## Phase 1 status (2026-12-01)

| Item | Status | Evidence / limits |
|---|---|---|
| Project-owned taxonomy and 24-column schema | Complete | See [`PHASE1_DATA_SPEC.md`](PHASE1_DATA_SPEC.md). Taxonomy IDs and field names are AI Compass design choices, not copied from an external repository. |
| Historical fleeceware seed | Partial, bounded | Five named examples from Sophos X-Ops (2023) are recorded with identifiers and source dates. Current app status/pricing remains unknown; no unsupported entries were added to reach a quota of 20. |
| Product identity lookup seed | Complete, narrow scope | 25 official product identities; all have `risk_status: not_assessed`, so presence does not imply safety/privacy certification. |
| Privacy profiles | Complete for current seed | 25 source-linked records include plan/feature scope and unknown fields. Recheck policies before public display. |
| CSV | Smoke-test fixture only | 60 synthetic rows, all explicitly marked synthetic; not a training/evaluation dataset. |
| Canonical training matrix | Specified; partial data | 14 model features + `app_name`/`label` (16 columns); evidence/provenance stays in a sidecar. See [`PHASE1_TRAINING_DATA.md`](PHASE1_TRAINING_DATA.md). |
| Evidence-backed seed | Partial, not trainable | `ai_compass_training_seed.csv` has 7 observations (5 historical risk labels from one Sophos report; 2 current unknown snapshots); no negative class. Rust scores are saved separately. |
| Feature extraction | Implemented, preliminary | `backend/train/feature_extractor.py` uses the compiled Rust extension for complete descriptions/pricing excerpts and leaves incomplete/unknown fields blank. Python tests cover the contract. |
| Validation | Passed for fixtures/seed generation | `python backend/train/build_phase1_fixture.py && python backend/train/validate_phase1_data.py`; synthetic fixture remains 24 columns; real seed generator writes the 16-column matrix. |
| Real labeled classifier dataset | Not complete | More independent, evidence-backed positive and negative controls are needed; official identity alone is not a negative label. No classifier is trained. |

## Phase 2 status (2026-12-01)

| Item | Status | Evidence / limits |
|---|---|---|
| Cargo/Maturin/PyO3 setup | Complete | `rust/Cargo.toml`, `rust/pyproject.toml`; PyO3 0.22.6, CPython 3.11 editable install. |
| Buzzword feature | Implemented | Phrase-aware lexical score, bounded `[0, 1]`, empty input neutral at `0.5`; no accuracy/probability claim. |
| Pricing text signals | Implemented | Eight cautious review prompts; phrases do not establish deception. |
| Permission review ratio | Implemented | Category baseline, normalized/deduplicated names, contextual flags; not a security verdict. |
| Verification | Passed | `cargo fmt --check`; `cargo test` (9 passed); `maturin develop`; Rust-extension tests (9 passed); feature-extractor tests (7 passed); optimized release build and `git diff --check` passed after the phrase-coverage update. |
| Calibration/integration | Outstanding | The specified `×20` formula saturates the sample outputs (1.0/0.0), and a proposed `>0.4` threshold would misclassify the neutral empty score. Calibrate before classifier use. No backend API wiring yet. |

See [`PHASE2_RUST.md`](PHASE2_RUST.md) for build steps and the score/label caveats.

## Remaining phases

The current phase sequence and acceptance items are in [`MASTER_BUILD_PLAN.md`](MASTER_BUILD_PLAN.md). Phase 1's real labeled dataset is still outstanding; keep all synthetic rows out of training/evaluation and do not treat official product identity as a safety label. Phase 2 is complete; Phase 3 model training/evaluation and later phases remain as tracked there.
