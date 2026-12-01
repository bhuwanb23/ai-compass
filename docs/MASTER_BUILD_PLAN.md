# 🧭 AI Compass — Master Build Plan

**Status:** Phase 0 complete in the current workspace; Phases 1–9 not started.

**Scope:** Phase 0 through Phase 9

**Tracking note:** Checkboxes are marked only where a scaffold, command, or smoke test confirms the result. No real API credentials are included.

---

## Phase 0 — Project Bootstrap

- [x] **0.1** Monorepo folder structure creation — `ai-compass/` scaffold created.
- [x] **0.2** Git init + `.gitignore` + branch strategy — `main` and `dev` branches; bootstrap commit created.
- [x] **0.3** Python virtual environment + `requirements.txt` — Python 3.11.18 venv, dependency install, imports, and `requirements.lock` verified.
- [x] **0.4** Node environment + `package.json` — Vite/React dependencies and shadcn/ui initialized; build passes.
- [x] **0.5** Rust + maturin toolchain setup — stable Rust and maturin build/import smoke test passed in this workspace.
- [x] **0.6** `.env` setup — example files and local blank env copies are in place; no real API key was supplied or saved.
- [x] **0.7** Shared constants / config file (tool names, thresholds) — backend/frontend values scaffolded and import-tested.

### Phase 0 verification (2026-12-01)

- Python 3.11.18 environment installed through `uv`; requirements installed and Python imports passed.
- Node 20.20.2 / npm 10.8.2; Vite 8.4.0 production build passed. Oxlint reports one non-blocking Fast Refresh warning in the generated shadcn button component.
- Rust 1.100.1 / Cargo 1.100.1 and maturin 1.16.0; `maturin develop` compiled the PyO3 module and Python import/call smoke tests passed. Functions intentionally return placeholders until Phase 2.
- FastAPI `GET /api/health` returned HTTP 200 directly and through the Vite `/api` proxy.
- `trust_db.json` and `privacy_db.json` parse as valid JSON.
- Rust/Python toolchains and virtual environments are local development tools, not committed repository contents; recreate them on another machine using this README.

## Phase 1 — Data Layer

- [ ] **1.1** Build `trust_db.json` (known scams + legitimate tools + dark-pattern taxonomy).
- [ ] **1.2** Build `privacy_db.json` (per-tool privacy profiles — top 25–30 tools).
- [ ] **1.3** Build labeled training CSV for classifier (approximately 60–80 app listings).
- [ ] **1.4** Validate and sanity-check all JSON/CSV files.

## Phase 2 — Rust Module (`compass_core`)

- [ ] **2.1** `Cargo.toml` + `pyproject.toml` setup (maturin).
- [ ] **2.2** Implement `score_buzzword_density()`.
- [ ] **2.3** Implement `detect_pricing_dark_patterns()`.
- [ ] **2.4** Implement `score_permission_anomaly()`.
- [ ] **2.5** `maturin develop` build + Python smoke test.

## Phase 3 — ML Training Pipeline

- [ ] **3.1** Feature extraction script (raw app listing text → feature vector).
- [ ] **3.2** Model training (Random Forest + Logistic Regression comparison).
- [ ] **3.3** Evaluation (accuracy, confusion matrix, feature importances).
- [ ] **3.4** Serialize final model via `joblib`.
- [ ] **3.5** Wrapper Detector setup (MiniLM-L6-v2 + cosine-similarity baseline).

## Phase 4 — Backend (FastAPI)

- [ ] **4.1** App skeleton + Uvicorn + CORS + health check.
- [ ] **4.2** Startup model loader (`joblib` + sentence-transformers preload).
- [ ] **4.3** `POST /api/verdict` — full seven-step ML pipeline.
- [ ] **4.4** `POST /api/compare` — multi-tool comparison logic.
- [ ] **4.5** `GET /api/trending` — Arena API integration.
- [ ] **4.6** LLM integration (Gemini 2.0 Flash — plain + technical explanations).
- [ ] **4.7** Rust module import + wiring into pipeline.
- [ ] **4.8** Error handling, fallbacks, rate-limit guards.
- [ ] **4.9** Local end-to-end API testing (Postman / `curl`).

## Phase 5 — Frontend (React + Vite)

- [ ] **5.1** Vite project init + Tailwind v4 + shadcn/ui setup.
- [ ] **5.2** Routing setup (React Router v7) + layout shell.
- [ ] **5.3** Axios API client + environment config.
- [ ] **5.4** **Screen 1** — Home / Search (input bar, trending feed, Cmd+K).
- [ ] **5.5** **Screen 2** — Verdict Card (risk-score bar, reasons, privacy card, benchmark chart, plain/technical toggle).
- [ ] **5.6** **Screen 3** — Comparison View (TanStack Table + Recharts multi-line chart).
- [ ] **5.7** Loading skeletons + error states + empty states.
- [ ] **5.8** Mobile responsiveness pass.

## Phase 6 — Integration & QA

- [ ] **6.1** Frontend ↔ Backend full-flow test (verdict, compare, trending).
- [ ] **6.2** Edge-case testing (unknown tool, partial match, gibberish input).
- [ ] **6.3** Rust module integration verification (values flow correctly end-to-end).
- [ ] **6.4** LLM output-quality review (plain vs. technical explanations).
- [ ] **6.5** Performance check (response-time target: under 4 seconds).

## Phase 7 — Deployment

- [ ] **7.1** Backend deployment to Railway / Render (free-tier availability to be verified).
- [ ] **7.2** Cloud environment variables set securely.
- [ ] **7.3** Frontend deployment to Vercel, configured to use the live backend URL.
- [ ] **7.4** Live smoke test (three real queries end-to-end).

## Phase 8 — Demo & Documentation

- [ ] **8.1** `README.md` (setup, architecture diagram, how to run).
- [ ] **8.2** Three demo-query scripts (scam caught / legitimate confirmed / hyped model).
- [ ] **8.3** Loom demo video (two minutes — script, record, light edit).
- [ ] **8.4** Screenshots for Devpost (3–4 clean UI shots).

## Phase 9 — Devpost Submission

- [ ] **9.1** Fill project title + tagline.
- [ ] **9.2** Write problem statement + solution overview.
- [ ] **9.3** List key features + tech-stack section.
- [ ] **9.4** Upload screenshots + embed demo video.
- [ ] **9.5** Add repository link + live demo link.
- [ ] **9.6** Add team details.
- [ ] **9.7** Final review against judging rubric (Technical 30%, Creativity 20%, Impact 20%, Design 15%, Presentation 15%).
- [ ] **9.8** **Submit**.

## Recommended execution order

```text
Phase 0 → Phase 1 → Phase 2 & Phase 3 (parallel)
→ Phase 4 → Phase 5 → Phase 6 → Phase 7
→ Phase 8 → Phase 9
```

- Phases 2 and 3 can run in parallel: Rust development and ML training do not block each other.
- Phase 5 can begin with a UI skeleton while Phase 4 is being built; connect the frontend after the API contract is ready.

## Phase status convention

- **Not started:** no work recorded.
- **In progress:** some tasks started; remaining work listed in `docs/BUILD_TRACKER.md`.
- **Complete:** checked only after a command/test or artifact confirms the outcome.
- **Blocked:** record the dependency or environment issue rather than marking complete.
