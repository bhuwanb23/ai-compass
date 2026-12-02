# AI Compass — Build & Decision Tracker

**Updated:** 2026-12-01

**Workspace repository:** `/home/user/ai-compass`

**Current focus:** Phase 5 React + Vite frontend. The Phase 4 evidence-first API is implemented and smoke-tested through the Vite proxy; the frontend now provides search/trending, a stateful verdict view, and Trust DB-only comparison. Phase 3 remains closed without training: the 20-observation sidecar is evidence only (11 historically scoped positives, 9 unknowns, 0 negatives), and the complete-case training CSV has 0 eligible rows. Classifier and wrapper detection remain unimplemented.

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
- Earlier scaffold thresholds and labels (`legit`, `caution`, `avoid`) are not used by the Phase 4 verdict API. `overall_assessment.value` is qualitative only: `documented_risk`, `documented_legitimate`, `signals_only`, or `insufficient_evidence`; no combined score or probability is returned.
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
| Evidence-backed seed | Partial, not trainable | `phase1_observations.json` has 20 records (11 historical positive labels from three source groups: 5 Sophos observations, 5 AI-companion audit observations, and 1 Australian JustAnswer web-intake outcome; 8 current unknown snapshots and 1 U.S. FTC complaint retained unknown); no negative class. The five audit rows share one study group and are not independent sources. The complete-case `ai_compass_training_seed.csv` has 0 data rows because all positive vectors are incomplete and unknowns are excluded. Three adjacent/cross-domain/security leads remain separate. Rust features/prompts and binary-label source-group IDs are saved in the score sidecar. |
| Feature extraction | Implemented, preliminary | `backend/train/feature_extractor.py` computes derived values from complete listing/pricing text. Unknown-label and incomplete-feature records stay in the sidecar/scores output with blockers and are excluded from the training CSV; no imputation. |
| Validation | Passed for fixture and seed consistency | `backend/train/validate_phase1_data.py` checks the synthetic fixture; `backend/train/validate_training_seed.py` checks unique observations, exact/day-or-month observation dates, required source-group IDs for binary labels, the 14-feature/16-column contract, complete-case CSV/score alignment, no blank training features, and unlabeled risk leads. Both validators pass; 37 targeted Phase 1 Python tests passed at Phase 1 closure. The current full backend test suite has 51 passes; neither validator trains a model. |
| Real labeled classifier dataset | Not complete | The broader evidence-backed collection target remains 35–45 total observations; the minimum 12 positives + 12 negatives is 24 complete rows, not 30. Independent positive evidence and defensible negative controls are needed; official identity or zero Rust prompts alone are not labels. No classifier is trained. |

### Phase 1 scope decisions and next work

- Current official pricing-text Rust counts: Claude 1 (weekly usage-limit wording, not weekly billing), ChatGPT 0, Gemini 1 (cancellation-method wording), Copilot 3 (trial/renewal, limited-time offer, reference-price wording), and Perplexity 1 (limited-time credits). These are prompts, not findings.
- NextGen AI Chat Assistant is included as a chatbot listing but remains `unknown`; user-review billing/advertising allegations are unverified and no checkout audit was completed.
- Cal AI is outside the chatbot-centered observation matrix; its historical subscription report is in `phase1_risk_leads.json` because the app is a calorie tracker and the report says the issues were addressed.
- Chat & Ask AI / Chat AI is a chatbot, but the reported Firebase data exposure is a separate historical privacy/security lead, not a subscription-dark-pattern label; Malwarebytes reports remediation.
- Official snapshots for Claude, ChatGPT, Gemini, Copilot, and Perplexity all remain `unknown`. ChatGPT passes only the initial negative-control screen (verified seller, current listing/pricing capture, zero Rust prompts); it is a candidate, not a `0` label. Product identity, free access, and an empty detector result do not establish clean checkout/onboarding behavior. Claude’s one prompt is for weekly usage limits; Gemini’s prompt is a cancellation-method text check; Copilot’s three prompts concern disclosed trial/renewal, limited-time pricing, and reference price; Perplexity’s prompt concerns limited-time bonus credits. These are prompts, not findings.
- The November 2025 AI-companion UI study is admitted as five historical positive app observations, all sharing one academic source group; current Google Play pages are only product/package-ID cross-checks and no 2026 text or price is transferred to the study records.
- The user expanded scope to include chatbot-driven web purchase/intake funnels for non-AI services. JustAnswer now has two separate sidecar records: the ACCC Australian court outcome is a bounded positive (one source group), while the U.S. FTC complaint is retained as `unknown` because it is an allegation. The underlying service is human-expert Q&A; no AI-model use is inferred, and the jurisdictions/terms are not merged.
- The Mac Observer four-listing operation and the Mashable 2023 desktop-app report remain unadmitted pending stronger listing identity and directly inspectable case evidence; each article/source chain is one group, not multiple independent positives. DoNotPay capability claims, the Replika advertising petition, and emotional farewell pressure remain outside the subscription UI label set.
- Continue collecting independent, dated evidence and comparable controls; keep out-of-scope events separate. Do not train while no negative class exists and the minimum complete-case counts are unmet.

## Phase 2 status (2026-12-01)

| Item | Status | Evidence / limits |
|---|---|---|
| Cargo/Maturin/PyO3 setup | Complete | `rust/Cargo.toml`, `rust/pyproject.toml`; PyO3 0.22.6, CPython 3.11 editable install. |
| Buzzword feature | Implemented | Phrase-aware lexical score, bounded `[0, 1]`, empty input neutral at `0.5`; no accuracy/probability claim. |
| Pricing text signals | Implemented | Eight cautious review prompts; phrases do not establish deception. |
| Permission review ratio | Implemented | Category baseline, normalized/deduplicated names, contextual flags; not a security verdict. |
| Verification | Passed | `cargo fmt --check`; `cargo test` (9 passed); `maturin develop`; Rust-extension tests (9 passed); feature-extractor tests (7 passed); optimized release build and `git diff --check` passed after the phrase-coverage update. |
| Calibration/integration | Classifier calibration outstanding; heuristic API wiring complete | The specified `×20` formula saturates sample outputs (1.0/0.0), and a proposed `>0.4` threshold would misclassify the neutral empty score. The Phase 4 API exposes the Rust functions as separate review signals only; calibration is still required before any future classifier use. |

See [`PHASE2_RUST.md`](PHASE2_RUST.md) for build steps and the score/label caveats.

## Phase 3 — Closed without training (2026-12-01)

| Item | Status | Evidence / limits |
|---|---|---|
| Training corpus readiness | Blocked; no training | The sidecar has 20 observations (11 historical positives, 9 unknowns, 0 negatives); the complete-case training CSV has 0 rows. Synthetic rows remain fixture-only. |
| Classifier training/evaluation/export | Not implemented by scope | No model training, metrics, serialized model, or inference probability was produced. |
| Wrapper detector | Not implemented by scope | No sentence-transformer was loaded and no embeddings/similarities were computed. |

Phase 3 is explicitly closed for this prototype without training. This is not a claim that the data requirements were satisfied. Keep `backend/app/ml/classifier.py` and `wrapper_detector.py` as placeholders; do not load joblib or sentence-transformers in Phase 4.

## Phase 4 — Evidence-first backend (2026-12-01)

| Item | Status | Evidence / limits |
|---|---|---|
| 4.1 FastAPI, CORS, startup, health | Complete | App title/version set; CORS reads configured origins; startup loads both Trust DB groups and fails if the file/data is missing or invalid; `/api/health` reports 30 Trust DB records and implementation states. |
| 4.2 Model loader | Intentionally not implemented | Phase 3 is closed without training; no joblib model or sentence-transformer is loaded. |
| 4.3 `POST /api/verdict` | Complete for approved scope | Trust DB match and independent Rust heuristic signals retain statuses/input provenance. Non-exact name matches require informative token overlap to avoid matches based only on generic terms such as “assistant.” Missing inputs are `insufficient_input`; there is no combined score/probability. Classifier/wrapper statuses remain `not_implemented`. |
| 4.4 `POST /api/compare` | Complete for approved scope | Validates two or three distinct names and returns Trust DB lookup results only. |
| 4.5 `GET /api/trending` | Complete with upstream fallback | Attempts Arena's text leaderboard; live rows can be empty/unavailable. It still returns all five dated historical-risk records without claiming current status. |
| 4.6 Gemini explanations | Complete with per-call fallback | Configured `GEMINI_API_KEY` only; Gemini 2.0 Flash is optional. Plain and technical calls independently report `llm` or `fallback`; no key is hardcoded. |
| 4.7 Rust wiring | Complete with graceful degradation | Optional `compass_core` import; if unavailable, verdict remains HTTP 200 with Trust DB data and Rust signals marked unavailable where inputs were supplied. |
| 4.8 Validation/errors | Complete | Malformed requests return 422; absent Trust DB fails startup; Arena/LLM failures degrade to empty/fallback output. |
| 4.9 Endpoint tests | Complete | `backend/tests/test_api_endpoints.py` covers Genie, Claude, an unknown app with signals (including a generic “Unknown Assistant” false-positive regression), missing inputs, Rust fallback, comparison, trending, validation, startup failure, and per-call LLM fallback. |

**Verification (2026-12-01):** `backend/.venv/bin/python -m pytest -q backend/tests` passed (51 tests; one Starlette deprecation warning). `compileall`, `git diff --check`, `validate_training_seed.py`, and `validate_phase1_data.py` passed. The seed validator still reports 0 complete binary-labeled training rows and blocks training.

The Phase 4 API uses only these `overall_assessment.value` strings: `documented_risk`, `documented_legitimate`, `signals_only`, and `insufficient_evidence`. A `documented_legitimate` result confirms only an official identity match; it is not a safety/privacy certification. Historical risk matches are explicitly date-scoped, and all Rust outputs are qualified heuristics/review prompts, never probabilities or findings.

## Phase 5 — React + Vite frontend (2026-12-01)

| Item | Status | Evidence / limits |
|---|---|---|
| 5.1 Project/config | Implemented | Existing Vite + React scaffold retained; Tailwind v4 and shadcn config/components are present; `@` alias works in Vite/jsconfig; `.env` has `VITE_API_BASE_URL=http://localhost:8000`; dev/preview `/api` proxies to the configured backend. |
| 5.2 API client | Implemented | Axios 15-second timeout, verdict/compare/trending helpers, structured errors, exact 0/422/500 messages, and request activity tracking. Browser calls use relative `/api` URLs for local proxying. |
| 5.3 Routing/layout | Implemented | `createBrowserRouter` routes `/`, `/verdict`, `/compare`; sticky 56px nav, 1024px content shell, footer, and React-context-backed global progress indicator. |
| 5.4 Home | Implemented | Search with collapsible optional details, inline errors, how-it-works cards, trending documented risks, and Arena empty/loading/error states. |
| 5.5 Verdict | Implemented | Router-state handling, four qualitative assessment badges, Trust DB evidence, plain/technical tabs, separate Rust signal cards, and collapsed not-assessed section. Match scores are labeled as name similarity, not confidence/risk. |
| 5.6 Compare | Implemented | Two required inputs plus optional third, Trust DB match cards only, API scope note, skeleton and inline error states. |
| 5.7 Async states | Implemented | Skeletons, inline API errors, empty states, direct `/verdict` fallback, and global loading indicator. |
| 5.8 Responsive styling | Implemented in CSS | Single-column mobile verdict/home/compare layouts; mobile nav links are hidden as permitted. Automated browser viewport measurement is not available in this environment. |

**Verification (2026-12-01):** `npm run build` passed with route-level code splitting and no chunk-size warning. `npm run lint` completed with 4 non-blocking `react/only-export-components` warnings in generated shadcn variant exports. The dev server and API both started; `/`, `/verdict`, `/api/health`, `/api/verdict` (Genie, Claude, and unknown-with-inputs), `/api/compare`, and `/api/trending` returned expected HTTP responses through the Vite `/api` proxy. Live preview is running on port 5173. A graphical browser/mobile visual pass remains manual.

## Remaining phases

The current phase sequence and acceptance items are in [`MASTER_BUILD_PLAN.md`](MASTER_BUILD_PLAN.md). Phase 1's real labeled dataset remains incomplete; keep synthetic rows out of training/evaluation and do not treat official product identity as a safety label. Phase 2 is complete. Phase 3 was closed without training; do not reopen training unless the user explicitly changes scope and the dataset gates are met. Phase 4 implementation/tests and Phase 5 UI work are recorded above; Phase 6 integration QA, deployment, and demo work remain tracked in the master plan.
