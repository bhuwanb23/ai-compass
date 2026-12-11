<p align="center">
  <img src="assets/logo-512.png" alt="AI Compass logo" width="128" />
</p>

<h1 align="center">AI Compass</h1>

<p align="center"><b>Evidence before hype.</b></p>

<p align="center">
  Cut through the AI hype in 10 seconds — check any AI app, tool, or model against <i>documented evidence</i> and <i>visible heuristic signals</i>, instead of a black-box score nobody can audit.
</p>

<p align="center">
  <a href="https://github.com/bhuwanb23/ai-compass/actions/workflows/ci.yml"><img src="https://github.com/bhuwanb23/ai-compass/actions/workflows/ci.yml/badge.svg" alt="CI status" /></a>
  <img src="https://img.shields.io/badge/tests-62%20passed-brightgreen" alt="62 backend tests passing" />
  <img src="https://img.shields.io/badge/python-3.13-blue" alt="Python 3.13" />
  <img src="https://img.shields.io/badge/frontend-React%2019%20%2B%20Vite%208-61dafb" alt="React 19 + Vite 8" />
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT license" />
  <img src="https://img.shields.io/badge/rust-PyO3%20%2B%20maturin-dea584" alt="Rust extension via PyO3" />
</p>

<p align="center">
  <img src="assets/screenshots/home-desktop.png" alt="AI Compass home screen — verdict form, documented risks, and the dated Arena snapshot" width="900" />
</p>

---

## Why AI Compass exists

AI tools are sold with superlatives and scored by black boxes. AI Compass takes the opposite route: every answer is built from **traceable, source-linked records** and **separate heuristic signals** you can inspect yourself. When the evidence isn't there, it says so — *"insufficient evidence"* — instead of inventing a number.

### What makes it different

| | Typical AI "checker" | AI Compass |
|---|---|---|
| Verdict | Single 0–100 score from a model | 4 evidence states — `documented_risk`, `documented_legitimate`, `signals_only`, `insufficient_evidence` — no invented score |
| Evidence | Hidden training data | Curated Trust DB (33 records) + Privacy DB (25 profiles), each with source, date, and scope |
| Heuristics | Baked into the score | 3 independent Rust signals (buzzword density, pricing dark patterns, permission anomalies) shown as review *prompts*, never findings |
| Missing data | Confident guess | Explicit "unknown" — gaps stay visible |
| Leaderboard | "Live" ranks, stale data | Arena rows labelled with their snapshot date when upstream's current board is unavailable |
| Explanations | LLM free-styles | Gemini explanations grounded in retrieved evidence — or a deterministic evidence-only fallback when no key is configured |
| ML claims | "Trained on thousands of apps" | A training **gate** that refuses to train until ≥12 complete, real rows per class exist. Today: blocked, honestly |

![How a verdict is layered](assets/diagrams/verdict-layers.png)

## How it works

```
Check "Genie" ──► Trust DB match (strict >80, fuzzy + token guard) ──► documented_risk
Check "Claude" ─► Identity record + Privacy profile ─────────────────► documented_legitimate
Unknown app ────► Rust heuristics on your inputs only ───────────────► signals_only / insufficient_evidence
```

Every verdict keeps its layers separate and visible:

![Evidence pipeline](assets/diagrams/evidence-pipeline.png)

| Layer | Source | What it can (and cannot) do |
|---|---|---|
| **Trust DB identity match** | 8 historical risk records (5 app reports + 3 regulator actions) + 25 official-product identities | Matches name/aliases only when the fuzzy score is **strictly > 80** and shares a distinctive (non-generic) token. Historical records stay `current_status: unknown`. Identity ≠ safety certification. |
| **Privacy profile** | 25 plan-/surface-scoped profiles | Descriptive evidence (training use, retention, third-party processing + controls). **Never changes the overall assessment.** |
| **Rust heuristic signals** | `compass_core` (PyO3) on supplied text only | Buzzword density, pricing dark-pattern prompts, permission review flags. Raw review cues — not probabilities, not findings. |
| **Explanation** | Gemini 2.0 Flash (`google-genai`) or fallback | Plain + technical views generated from the retrieved evidence; without `GEMINI_API_KEY`, a deterministic evidence-only text is used instead. |
| **Arena benchmark** | Arena AI leaderboards (v1 API) | Context only, on the Home page. Currently served as a dated snapshot (2026-10-01) because upstream's latest board is broken — and labelled as such. |

![Trust matrix](assets/diagrams/trust-matrix.png)

## Architecture

![System architecture](assets/diagrams/system-architecture.png)

- **`backend/`** — FastAPI app. Lifespan loads both JSON databases (startup fails loudly if either is missing/invalid). Routers: `POST /api/verdict`, `POST /api/compare`, `GET /api/trending`, `GET /api/health`.
- **`frontend/`** — Vite + React 19 + Tailwind v4 + shadcn/ui. Lazy routes for Home / Verdict / Compare, sticky nav, API-activity progress bar, skeleton/empty/error states.
- **`rust/`** — PyO3 extension (`compass_core`) built with maturin: `score_buzzword_density`, `detect_pricing_dark_patterns`, `score_permission_anomaly`. If the extension is unavailable, the API degrades gracefully and marks signals `unavailable`.

![Multi-signal review](assets/diagrams/signal-stack.png)

## The ML story — designed, gated, honestly blocked

Phase 3 (classifier + wrapper detector) is **closed without training, by design** — and the code enforces it:

![ML pipeline gate](assets/diagrams/ml-pipeline-gate.png)

- `backend/train/data/phase1_observations.json` — 20 source-grouped observations (11 positive, 9 unknown, **0 verified negatives**)
- `backend/train/feature_extractor.py` — the locked 14-feature contract; complete-case only, nothing imputed
- `backend/train/train_classifier.py` — runs the ≥12-rows/class gate first (currently `BLOCKED`, exit 1, no artifact written) and **refuses the synthetic smoke fixture by filename** (exit 2)
- `backend/app/ml/` — honest `not_implemented` classifier/wrapper stubs; the hype scorer delegates to the real Rust buzzword signal

Unblocking Phase 3 needs defensible negative controls and complete feature vectors — not more code. See [`docs/CURRENT_STATUS.md`](docs/CURRENT_STATUS.md) (B1–B3).

## Quickstart

### Local development

**Backend** (Python 3.13 verified; requires ≥3.11):

```bash
cd backend
python3.13 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
python -m pip install -U pip
pip install -r requirements.txt maturin
cp .env.example .env                 # add GEMINI_API_KEY only if you want live LLM explanations

# Rust extension (activate the venv first, or set VIRTUAL_ENV to it):
cd ../rust && maturin develop && cd ../backend

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0        # Vite proxies /api → backend :8000
```

**Tests** (run from the repo root — tests import `backend.*`):

```bash
python -m pytest backend/tests -q    # 62 passed
python backend/train/validate_phase1_data.py
python backend/train/validate_training_seed.py   # passes; prints the BLOCKED training gate
```

### Docker (single-host)

```bash
docker compose up --build            # repo root → frontend :5173, backend :8000
```

`backend/Dockerfile` builds the Rust extension with maturin into a slim runtime (honors `$PORT`); `frontend/Dockerfile` serves the built SPA via nginx with an `/api` proxy. For split hosting, deploy the backend image anywhere and set `VITE_API_BASE_URL` at frontend build time.

## API at a glance

| Endpoint | What it returns |
|---|---|
| `GET /api/health` | DB entry counts, Rust module status, ML stub statuses |
| `POST /api/verdict` | Trust match + privacy profile + 3 Rust signals + 4-state assessment + plain/technical explanations |
| `POST /api/compare` | Side-by-side Trust/Privacy lookups for 2–3 distinct tools (no combined score, by design) |
| `GET /api/trending` | Arena top models (live or date-labelled snapshot) + the 5 documented historical risks |

Interactive docs at `/docs` when the backend is running.

## Screenshots

<p align="center">
  <img src="assets/screenshots/verdict.png" alt="Verdict screen" width="880" /><br/>
  <sub>Verdict — evidence, privacy profile, and heuristic signals kept separate.</sub>
</p>

<p align="center">
  <img src="assets/screenshots/compare.png" alt="Compare screen" width="880" /><br/>
  <sub>Compare — documented records only; no classifier or combined score is computed.</sub>
</p>

## Tech stack

| Layer | Choices |
|---|---|
| Frontend | React 19, Vite 8, Tailwind CSS v4, shadcn/ui (Radix), oxlint |
| Backend | FastAPI, Pydantic v2, httpx, RapidFuzz (shared `fuzzy_match.py` policy for both DBs) |
| Native | Rust + PyO3/maturin (`compass_core`) |
| Data | JSON evidence stores with source/date/scope provenance; CSV training seed behind a complete-case gate |
| ML (gated) | scikit-learn / sentence-transformers planned — blocked on real labeled data, see above |
| LLM (optional) | Google `google-genai` SDK, Gemini 2.0 Flash, deterministic fallback without a key |
| Tooling | pytest (62 tests), GitHub Actions CI (tests + validators + `cargo test` + frontend build/lint + Docker image builds) |

## Project status & roadmap

**Implemented:** Phases 0–2 (data layer + Rust heuristics) and 4–5 (API + UI), plus a Phase 6 QA pass (API timing <4s incl. cold trending, edge cases, desktop/mobile browser pass).

**Deliberately not done (yet):** hosted deployment (Phase 7 — Docker/CI scaffolding is in place), demo/Devpost submission (Phase 8–9; launch-video assets exist under `brag-output/`), and ML training (Phase 3 gate — needs real negative-class data). Speculative features from the original product spec — a 0–100 risk score, "try this instead" card, benchmark chart on the verdict page, browser extension — remain roadmap, not promises.

Full, verified status — including every blocker and gap — lives in [`docs/CURRENT_STATUS.md`](docs/CURRENT_STATUS.md).

## Documentation

- [Current Status](docs/CURRENT_STATUS.md) — verified snapshot of what's done, blocked, and next
- [Master Build Plan](docs/MASTER_BUILD_PLAN.md) · [Product Spec](docs/PROJECT_SPEC.md) · [Architecture](docs/ARCHITECTURE.md)
- [Phase 1 Data Spec](docs/PHASE1_DATA_SPEC.md) · [Phase 1 Training Data](docs/PHASE1_TRAINING_DATA.md) · [Phase 2 Rust](docs/PHASE2_RUST.md)
- [Research & Judging Notes](docs/RESEARCH_AND_JUDGING.md) · [Build Tracker](docs/BUILD_TRACKER.md)

## Project layout

| Path | What lives there |
|---|---|
| `backend/` | FastAPI app, evidence databases, ML gate scaffolding, training scripts |
| `frontend/` | React SPA (Home / Verdict / Compare) |
| `rust/` | `compass_core` PyO3 extension |
| `assets/` | Logo suite, diagrams (SVG + PNG), screenshots, social preview |
| `docs/` | Specs, research, build plan, current status |

---

<p align="center"><i>AI Compass — evidence-first AI tool assessment. Lookups are evidence references, not safety certifications or probabilities.</i></p>
