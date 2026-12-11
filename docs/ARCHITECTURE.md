# AI Compass — Technical Architecture

**Architecture version:** Proposed full-stack architecture  
**Added:** 2026-12-01  
**Status:** Full-stack proposal plus the implemented Phase 4 evidence-first API and Phase 5 React/Vite frontend; Phase 6 integration QA remains.

**Implementation override:** Phase 3 is closed without training. The current Phase 4/5 contracts are recorded in [`MASTER_BUILD_PLAN.md`](MASTER_BUILD_PLAN.md) and [`BUILD_TRACKER.md`](BUILD_TRACKER.md): no classifier probability, combined risk score, or wrapper similarity is produced. The model/training sections below remain future design proposals, not implemented behavior.

**Scope note:** This proposal supersedes the earlier Streamlit/Gradio suggestion. The latest Master Build Plan explicitly schedules comparison, a trending feed, and the Technical ↔ Plain Language toggle; the original v2 product spec had treated them as future work. The weekly digest details remain unclear.

## 1. Architecture at a glance

```text
Browser
  React 19 + Vite + Tailwind CSS v4 + shadcn/ui
  Input → verdict / Trust DB comparison / trending feed
                 │ JSON REST
                 ▼
Python API — FastAPI + Uvicorn + Pydantic
  ├─ Orchestrator: /api/verdict, /api/compare, /api/trending, /api/health
  ├─ Retrieval / RAG against curated records
  ├─ scikit-learn risk classifier
  ├─ Sentence Transformers wrapper similarity
  ├─ Arena benchmark client
  ├─ Optional LLM explanation layer (Gemini or OpenAI)
  └─ Optional Rust text-scoring extension via PyO3
       ├─ JSON/SQLite trust and privacy data
       └─ External Arena leaderboard API
```

### Proposed component responsibilities

| Component | Responsibility | Proposed technology |
|---|---|---|
| Web client | Search, verdict card, charts, comparison UI | React, TypeScript, Vite, Tailwind, shadcn/ui |
| API/orchestrator | Validate requests, collect signals, combine response | FastAPI, Uvicorn, Pydantic |
| Risk model | Estimate fleeceware-pattern risk from listing features | scikit-learn, joblib |
| Wrapper similarity | Compare descriptions with known legitimate/free tools | sentence-transformers, cosine similarity |
| Hype/benchmark logic | Compare claim summary with dated benchmark history | Python rules + Arena API |
| Explanation | Explain retrieved evidence in plain/technical language | Gemini or OpenAI API, optional |
| Fast text rules | Buzzword, simple price, and permission heuristics | Rust + PyO3, optional |
| Curated knowledge | Known app patterns, alternatives, privacy records | JSON initially; SQLite is an alternative |

## 2. Product scope alignment

The supplied architecture depicts three screens and four API routes. The Master Build Plan scheduled several capabilities that the earlier v2 product spec called future work. Status today (per `docs/CURRENT_STATUS.md`): verdict, comparison, trending, and the Technical ↔ Plain Language toggle are **implemented** under the Phase 4/5 evidence-first contracts; the classifier and wrapper detector remain **not implemented** (Phase 3 closed without training — gate-checked scaffolding only). The expanded scope still needs a realistic time/cutline review:

| Capability | Earlier v2 status | Current status | Item |
|---|---|---|---|
| Single query → verdict | MVP | Implemented | Home/verdict screens; `/api/verdict`. |
| Benchmark trend/chart | MVP only where data is available | Partial (trending feed only) | Trending feed on home; no per-verdict chart. |
| X-vs-Y comparison | Future | Implemented (name lookup only) | `/api/compare`, Compare screen (Phases 4.4 and 5.6). |
| Basic trending feed | Future | Implemented (graceful degradation) | `/api/trending`, Home feed (Phases 4.5 and 5.4); a full weekly digest is not specified. |
| Technical ↔ Plain Language toggle | Future | Implemented | Backend explanations and verdict UI (Phases 4.6 and 5.5). |
| Rust text scorer | Newly proposed | Implemented | `compass_core` PyO3 extension (Phase 2 module, Phase 4.7 integration); built/verified via maturin in the local venv. |

The sample tool names, scores, prices, ranks, and privacy statements in the screen mockups are illustrative, not verified product findings.

## 3. Frontend proposal

### Stack from the supplied architecture

| Package | Proposed version | Purpose |
|---|---|---|
| React | 19.x | Component UI. |
| Vite | 7 or 8 | Development server and bundler. Exact major version is not locked. |
| Tailwind CSS | v4 | Utility styling and theme/dark mode. |
| shadcn/ui | Latest | Copy-owned accessible UI components. |
| Recharts | Latest / example uses 2.12 | Benchmark trend charts. |
| React Router | v7 | Routes for verdict, comparison, and trending views. |
| TanStack Table | Latest / example uses 8.x | Comparison table. |
| Supporting packages | Radix UI, `class-variance-authority`, `clsx`, `tailwind-merge`, `lucide-react`, Axios | UI primitives, class handling, icons, and HTTP client. |
| TypeScript | 5.x | Static typing. |

The notes cite “Shadcn Admin by satnaing,” a star count, and several version claims as selection rationale. Those details are time-sensitive and should be cited/checked before they appear in a submission. The project can use shadcn/ui components without adopting an admin dashboard template.

### Proposed screens

1. **Home / verdict input:** brand/header, one input (“type a name, paste a link”), Check It action, sample queries, Cmd+K, and a trending feed. The latest Master Build Plan schedules the feed; the data source/refresh rules still need definition.
2. **Verdict card:** verdict badge, evidence-backed reasons, privacy profile card (Privacy DB), heuristic signal cards, and the Technical ↔ Plain Language control. There is no combined risk-score bar or benchmark chart in the evidence-first build; the classifier/wrapper sections remain not assessed. The mock `ChatGenie Pro` score of 87 and related details are placeholders.
3. **Comparison view:** side-by-side Trust DB match and Privacy DB profile (training use, retention, third-party processing, controls, source) per tool. The supplied ChatGPT/Claude/Gemini ELO and privacy cells are mock values; verify every cell before use. Comparison is implemented as a name-only lookup with no combined score.

### Proposed shadcn/ui components

- `Card`: verdict, alternative, and privacy cards.
- `Badge`: trust status.
- `Progress`: risk-score bar.
- `Table`: comparison view.
- `Toggle`: explanation mode, if shipped.
- `Command`: optional quick-search palette.
- `Tooltip`: score/evidence explanations.
- `Skeleton`: loading state.
- `Tabs`: optional result sections.

**UX constraint:** Keep the core query-to-verdict interaction simple. More routes and charts should not obscure the evidence or force users to interpret technical metrics.

## 4. Python API proposal

### Runtime and packages

- FastAPI + Uvicorn for HTTP serving.
- Pydantic request/response models.
- Load the trained classifier once during app startup/lifespan.
- Run CPU-bound model prediction outside the async event loop (the notes suggest `fastapi.concurrency.run_in_threadpool` or a thread executor).
- Use `httpx` or `requests` for upstream API calls, with timeouts and error handling.
- Use `python-dotenv` for local configuration; secrets must not be committed.
- `polars` is suggested for data processing, but may be unnecessary for the small prototype dataset.
- CORS is required for separate local/deployed origins. The notes list `fastapi-cors`; verify whether that dependency is needed. FastAPI commonly provides CORS middleware directly.

### Proposed API routes

#### `POST /api/verdict`

Request:
```json
{"query":"ChatGenie Pro"}
```

Illustrative response shape:
```json
{
  "tool_name":"ChatGenie Pro",
  "verdict":"avoid",
  "scam_score":87,
  "reasons":["..."],
  "alternative":{"name":"...","url":"..."},
  "privacy":{"...":"..."},
  "benchmark":{"...":"..."},
  "explanation_plain":"...",
  "explanation_technical":"..."
}
```

This is a contract sketch, not a validated schema. Add evidence references, checked dates, confidence/unknown states, and versioned fields before treating it as production-grade. Avoid returning a score or claim if its required evidence is missing.

#### `POST /api/compare`

Request: `{"tools":["ChatGPT","Claude","Gemini"]}`. Response: per-tool Trust DB match plus Privacy DB profile. Implemented in Phase 4.4 as a name-only lookup (no classifier/Rust score).

#### `GET /api/trending`

Proposed response groups: `new_models`, `new_scams`, and `rank_changes`. The basic trending endpoint/feed is scheduled in Master Build Plan Phase 4.5; no trusted data source or refresh pipeline for `new_scams` is specified yet.

#### `GET /api/health`

Proposed response: service status and whether required models/data loaded. Do not expose secrets or sensitive diagnostics.

## 5. Proposed `/api/verdict` signal pipeline

The supplied design sketches these stages:

1. **Input/entity classification:** determine whether the query refers to an app, model, or general recommendation request. The earlier v1 plan proposed LLM-based intent classification; this can be a simpler deterministic/entity lookup for the MVP.
2. **Trust database retrieval:** exact/fuzzy alias match in `trust_db.json`; exact, sourced records may use a cached fast path.
3. **Fleeceware classifier:** extract listing/metadata features and return risk estimate plus feature contributions.
4. **Wrapper detector:** encode product descriptions with `all-MiniLM-L6-v2`, compare against known free/legitimate tools, and return a qualified match.
5. **Benchmark lookup:** request current and historical Arena data when the input is a model; calculate metric/rank deltas only when both observations exist.
6. **Rust heuristics (optional):** calculate keyword, price-format, and permission-rule features.
7. **Explanation layer:** optionally use an LLM to summarize retrieved evidence in plain language (and optionally technical language). The LLM should not invent missing facts or decide the verdict without evidence.

Each signal should retain its source, timestamp, and type (observed fact, curated report, model estimate, heuristic, or generated explanation). A final “unknown/insufficient evidence” state is needed when records or data are absent.

## 6. ML and AI components proposed

### Model 1 — Fleeceware risk classifier

| Attribute | Proposal in supplied notes |
|---|---|
| Type | Random Forest or gradient-boosted trees in scikit-learn; earlier plan also allowed logistic regression. Final model is undecided. |
| Data | 50–80 manually labeled app listings/records. |
| Candidate features | `price_per_week`, permission count, review sentiment, buzzword density, free-trial flag, auto-convert flag, pricing-pattern count, description length, developer’s other-app count, and days since last update. |
| Output | `scam_probability` from 0.0–1.0, feature importance/contributions, and a display score. |
| Serialization | `joblib.dump`, loaded once by FastAPI. |
| Proposed target | 85%+ on a held-out set of 10–15 examples; this is an aspiration, not a result. |

The test sample is very small; a percentage can move sharply with one example. Report the test-set size, confusion matrix, precision/recall/F1, and limitations. Call the output a risk score unless probabilities are calibrated. The project’s result must be measured independently from DARKFLEECE’s published result.

### Model 2 — Wrapper similarity detector

- Proposed model: `sentence-transformers/all-MiniLM-L6-v2`, described in the notes as a 33M-parameter model producing 384-dimensional embeddings.
- Pre-encode descriptions for roughly 20–30 known free/legitimate tools.
- Encode the candidate app description and compute cosine similarity.
- Proposed threshold: similarity greater than 0.85.
- Proposed result: matched tool, similarity score, and alternative URL.

The threshold is not validated and similarity does not establish that an app is an unauthorized wrapper or a scam. Show a likely match and evidence, then validate the threshold on examples. The supplied notes say this baseline is English-oriented and may perform poorly on non-English text; treat English-only support as an explicit limitation until tested.

### Model 3 — Hype-vs-substance scorer

- **Type:** rule-based/heuristic combination of marketing-claim language and Arena benchmark data; not a separately trained classifier in this proposal.
- **Inputs:** claim intensity (potentially from the Rust buzzword scorer or an LLM) and dated benchmark score/rank movement.
- **Labels proposed:** “Genuine,” “Marginal,” or “Unverified.”
- **Important:** no benchmark data means “unverified,” not “poor model.” Score changes and rank changes must be kept distinct.

### Model 4 — LLM/RAG explanation layer

- Proposed providers: Gemini (the notes mention Gemini 2.0 Flash) or OpenAI GPT-4o-mini.
- Retrieval context: trust database, app evidence, privacy record, classifier output, wrapper similarity, and benchmark facts.
- Proposed outputs: short plain-language explanation and an optional technical explanation.
- Provider pricing, quota, SDK, model availability, and current terms are time-sensitive and must be checked. The “15 RPM” and token price quoted in the notes are not guarantees.

## 7. Optional Rust module: `compass_core`

### Proposed purpose

A PyO3 extension would expose simple text/metadata heuristics to Python:

1. `score_buzzword_density(description)`: count marketing terms such as “revolutionary,” “groundbreaking,” “state-of-the-art,” “powered by advanced AI,” “next-generation,” “unprecedented,” “game-changing,” and “cutting-edge,” compared with terms such as “transformer,” “attention,” “fine-tuned,” “benchmark,” “perplexity,” “latency,” “throughput,” “parameters,” “open-source,” and license names.
2. `detect_pricing_dark_patterns(pricing_text)`: flag per-week pricing, a “free trial” combined with “auto,” and monthly pricing without an annual comparison.
3. `score_permission_anomaly(category, permissions)`: compare against simple category allowlists (the note gives `ai_chat`, `ai_image`, and `ai_writing` examples) and return anomaly count/score.

### Proposed tooling

- PyO3 Python bindings.
- `maturin` to build/install the extension (`maturin develop` during development).
- Cargo crate `compass_core`, version `0.1.0`, edition 2021, `cdylib`, PyO3 `0.22` with `extension-module`.

### Engineering review notes

- The supplied Rust snippet is illustrative, not verified buildable code; it uses `HashMap` without showing an import and should be compiled/tested against the chosen PyO3 version before adoption.
- These operations are simple string/rule checks and are not known bottlenecks. The generic 8–12× speedup claim in the notes is not a result measured on AI Compass. Benchmark the Python baseline first; Rust should be optional and justified by measured latency or a clear learning/demo goal.
- Buzzword counts are not a reliable measure of technical substance on their own. Permission anomaly depends on a correct category taxonomy and trustworthy permission data.

## 8. Arena leaderboard integration proposal

The notes describe `api.wulong.dev` as a free, no-auth REST API, with current and date-specific leaderboard access. The supplied code sketch uses:

```text
https://api.wulong.dev/arena-ai-leaderboards/v1/leaderboard?name=text
https://api.wulong.dev/arena-ai-leaderboards/v1/leaderboard?name=text&date=YYYY-MM-DD
```

Expected fields stated in the notes include model name, vendor, ELO/score, confidence interval, and vote count. The notes also cite 5.6M+ anonymous blind pairwise votes for Arena ratings. All URL paths, fields, history support, and vote-count claims require verification before use. An earlier project note used the root URL `http://api.wulong.dev`; the scheme/path discrepancy is unresolved.

The Python sketch retrieves current and prior data, calls an undefined `find_model`, then calculates `elo_delta`, `rank_delta`, and votes. Before implementation, handle missing models, duplicate/renamed model IDs, failed requests, absent historical dates, and metric changes. Store observation dates and the actual benchmark name. Cache a last-known-good response for demo resilience.

## 9. Proposed data layer

### `trust_db.json`

The supplied schema groups records under `known_scams`, `known_legit`, and `dark_pattern_taxonomy`. Proposed fields include:

- App name, vendor, aliases, pattern, underlying tool/model, price, permissions, dark-pattern signals, source, download count, free tier, privacy differences, URL, Arena model ID, best-for tags, and verdict.
- Taxonomy examples: per-week pricing, auto-convert trial, hidden cancel button, permission overcollection, fake reviews, and misleading AI claims.

### `privacy_db.json`

Proposed fields include vendor, free/paid data-training behavior, retention, third-party sharing, permissions, and a privacy score. The supplied example contains ChatGPT and Claude records with specific retention/training claims. **These are mock values, not verified current policy statements.** A numeric privacy score needs a published scoring method; otherwise omit it or show the underlying facts instead.

### Training data

The proposed CSV contains 50–80 labeled app entries and engineered features. Keep raw source, capture date, label rationale, and train/test membership alongside the features. Do not silently mix synthetic examples with real app records.

## 10. Dependency proposals from the supplied architecture

### Frontend `package.json` concepts

- `react` / `react-dom` 19.x; `react-router-dom` 7.x.
- Vite, React plugin, TypeScript 5.x.
- Tailwind CSS 4.x and its Vite integration.
- Recharts and TanStack Table were removed from `frontend/package.json` as unused (the UI deliberately uses cards, not charts/tables); `table.jsx` was deleted. The rows above describe the original proposal, not the current build.
- Radix UI packages and common shadcn helpers (`class-variance-authority`, `clsx`, `tailwind-merge`, `lucide-react`).
- Axios for HTTP.

The original dependency list uses several `latest` tags and an example Vite 8 version. Pin compatible versions and commit a lockfile; verify the exact versions at implementation time. The supplied description that Recharts is “built on Radix UI” should be checked/corrected before reuse.

### Backend `requirements.txt` concepts

```text
fastapi>=0.110.0
uvicorn[standard]>=0.30.0
pydantic>=2.0
scikit-learn>=1.5.0
sentence-transformers>=2.7.0
joblib>=1.4.0
httpx>=0.27.0
google-generativeai>=0.8.0
polars>=1.0.0
python-dotenv>=1.0.0
```

The notes also list a `compass-core` package built with maturin and `fastapi-cors`; validate package names, SDKs, and versions. Keep dependencies minimal for the demo.

### Rust `Cargo.toml` concepts

```toml
[package]
name = "compass_core"
version = "0.1.0"
edition = "2021"

[lib]
name = "compass_core"
crate-type = ["cdylib"]

[dependencies]
pyo3 = { version = "0.22", features = ["extension-module"] }
```

## 11. Deployment proposal

| Component | Proposed host | Cost claim in supplied note | Verification needed |
|---|---|---:|---|
| React frontend | Vercel free tier | $0 | Current plan limits, build settings, and custom-domain needs. |
| FastAPI backend | Railway free tier or Render free tier | $0; Railway note says 500 hours/month | Current plan availability, sleep/usage limits, build support for Rust, and outbound API access. |
| Rust module | Bundled in Python image/package via maturin | N/A | Build wheels/runtime compatibility on the chosen host. |
| LLM | Gemini free tier in note | $0; note quotes 15 RPM | Current quota, model availability, billing, and data terms. |
| Arena API | `api.wulong.dev` | $0/no auth in note | Endpoint reliability, rate/usage terms, and data license. |

“Total cost: $0” is a proposal, not a verified guarantee. Keep secrets server-side; never put API keys in the React bundle. Production deployment should include timeouts, rate limits, error states, and a static/cached fallback for judging.

## 12. Proposed repository layout

```text
ai-compass/
├── frontend/
│   ├── src/components/{ui,VerdictCard,ComparisonTable,TrendingFeed,ScamScoreBar,PrivacyCard,BenchmarkChart,SearchInput}
│   ├── src/pages/{Home,Verdict,Compare}.tsx
│   ├── src/api/compass.ts
│   ├── src/App.tsx
│   ├── src/main.tsx
│   ├── package.json
│   └── vite.config.ts
├── backend/
│   ├── app/main.py
│   ├── app/routers/{verdict,compare,trending}.py
│   ├── app/ml/{classifier,wrapper_detector,hype_scorer,explainer}.py
│   ├── app/data/{trust_db.json,privacy_db.json,trained_model.joblib}
│   ├── app/utils/{arena_client,schemas}.py
│   ├── train/{prepare_data,train_classifier}.py
│   ├── train/training_data.csv
│   ├── requirements.txt
│   └── Dockerfile
├── rust/{src/lib.rs,Cargo.toml,pyproject.toml}
├── docs/{ARCHITECTURE.md,screenshots/}
├── README.md
└── .env.example
```

This is a proposed layout. The project can be simplified if Rust, comparison, or trending are deferred.

## 13. Technical differentiator narrative (claims to substantiate)

The supplied judging rationale proposes highlighting:

- React/shadcn for polished product UX.
- FastAPI/Pydantic for typed API contracts and auto-generated docs.
- A measured, explainable scikit-learn classifier.
- Embedding-based wrapper similarity.
- Arena historical data as an external evidence source.
- Rust/PyO3 as a multi-language extension.
- Multiple signals plus an LLM grounded in retrieved evidence.

These are architectural choices, not automatic score increases. The strongest technical story is a reproducible evaluation and evidence-backed workflow. Do not claim Rust performance gains, market uniqueness, API reliability, classifier accuracy, or judge reactions without evidence.

## 14. Architecture decisions still open

- Is the stack React + FastAPI, or the earlier Streamlit/Gradio option? The latest note proposes React/FastAPI; no implementation choice has been confirmed.
- Is Rust essential for the deadline? If kept, what measured or demonstrable benefit does it add?
- Are comparison, trending, and explanation-mode features MVP or roadmap?
- What are the final endpoint schemas and error/unknown response contract?
- Which versions are pinned and mutually compatible?
- What data is actually obtainable for app pricing, permissions, review sentiment, and trial/cancel flows?
- What source fields and historical dates are available from the Arena endpoint?
- What evidence is required before returning a high-confidence verdict?
- How are data freshness, cache expiry, and upstream-service failure handled?
- Which hosting tiers are currently free and support the Rust build?
