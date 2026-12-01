# AI Compass — Build & Decision Tracker

**Updated:** 2026-12-01

**Workspace repository:** `/home/user/ai-compass`

**Current focus:** Phase 1 evidence collection. The sidecar has 20 observations (11 historically scoped positive labels from three source groups—five Sophos cases, five observations from one academic AI-companion audit, and one Australian JustAnswer web-intake outcome—plus 8 current app unknowns and 1 separate U.S. FTC complaint unknown; no `0` labels). The user-approved scope includes chatbot-driven web purchase/intake funnels for non-AI services as separate surfaces. Current U.S. App Store and official price-card evidence has been captured for Claude, ChatGPT, Gemini, Copilot, and Perplexity. The complete-case training CSV is header-only (0 eligible rows), so model training/evaluation has not started.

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
| Evidence-backed seed | Partial, not trainable | `phase1_observations.json` has 20 records (11 historical positive labels from three source groups: 5 Sophos observations, 5 AI-companion audit observations, and 1 Australian JustAnswer web-intake outcome; 8 current unknown snapshots and 1 U.S. FTC complaint retained unknown); no negative class. The five audit rows share one study group and are not independent sources. The complete-case `ai_compass_training_seed.csv` has 0 data rows because all positive vectors are incomplete and unknowns are excluded. Three adjacent/cross-domain/security leads remain separate. Rust features/prompts and binary-label source-group IDs are saved in the score sidecar. |
| Feature extraction | Implemented, preliminary | `backend/train/feature_extractor.py` computes derived values from complete listing/pricing text. Unknown-label and incomplete-feature records stay in the sidecar/scores output with blockers and are excluded from the training CSV; no imputation. |
| Validation | Passed for fixture and seed consistency | `backend/train/validate_phase1_data.py` checks the synthetic fixture; `backend/train/validate_training_seed.py` checks unique observations, exact/day-or-month observation dates, required source-group IDs for binary labels, the 14-feature/16-column contract, complete-case CSV/score alignment, no blank training features, and unlabeled risk leads. Latest run: 31 Python tests passed; neither validator trains a model. |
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
| Calibration/integration | Outstanding | The specified `×20` formula saturates the sample outputs (1.0/0.0), and a proposed `>0.4` threshold would misclassify the neutral empty score. Calibrate before classifier use. No backend API wiring yet. |

See [`PHASE2_RUST.md`](PHASE2_RUST.md) for build steps and the score/label caveats.

## Remaining phases

The current phase sequence and acceptance items are in [`MASTER_BUILD_PLAN.md`](MASTER_BUILD_PLAN.md). Phase 1's real labeled dataset is still outstanding; keep all synthetic rows out of training/evaluation and do not treat official product identity as a safety label. Phase 2 is complete; Phase 3 model training/evaluation and later phases remain as tracked there.
