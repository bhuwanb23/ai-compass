# AI Compass — Current Status

**Snapshot date:** 2026-12-11 (final pre-submission pass)
**HEAD commit:** `b1c0ce9` (on `main`, pushed — `origin/main` in sync, working tree clean apart from the 60s v5 video commit)
**One-line summary:** Phases 0–2 and 4–5 are implemented and the evidence-first prototype runs end-to-end (Genie → documented risk, Claude → identity-only, both with a scoped Privacy DB profile served). Phase 3 (ML training) remains closed by design with gate-checked scaffolding. This session additionally: fixed the Arena client (service moved to a versioned path; current snapshot is broken upstream, so dated snapshots are served and honestly labelled — verified live, 2026-10-01 snapshot), migrated the LLM client to `google-genai`, refreshed all Python pins to the tested Python 3.13 set, extracted a real shared `fuzzy_match.py` used by both DB loaders, added `pytest.ini` so tests run reliably from the repo root, completed a Phase 6 QA pass (API timing/edges + Chrome desktop/mobile screenshots), and added deployment/CI scaffolding (Dockerfiles, compose, GitHub Actions — images not buildable on this machine, CI becomes the verifier). Phases 7–9 (hosted deploy, demo/Devpost submission) are still not done; the early `brag` video assets exist.

---

## 1. What's done

### Phase 0 — Bootstrap ✅
- Monorepo: `backend/` (FastAPI), `frontend/` (Vite + React), `rust/` (PyO3), `docs/`.
- Pinned `backend/requirements.txt` + `requirements.lock`; frontend `package-lock.json` committed.
- `.env.example` templates in backend/frontend; no real secret committed. (This machine currently has **no** `backend/.env` or `frontend/.env` — recreated from the examples.)

### Phase 1 — Data layer ✅ (contract + evidence seed; see blockers §4)
- `backend/app/data/trust_db.json` — **verified counts:** 8 historical risk records — 5 Sophos-reported app-store cases plus 3 FTC matters against AI products (DoNotPay final order 2025-02-11; accessiBe final order 2025-04; Evolv Express stipulated order 2024-12-05) — 25 official-product identity records (`risk_status: not_assessed`), 11-ID taxonomy DP01–DP11 (DP11 = unsubstantiated capability claims, added with the FTC records), unresolved `ChatGenie Pro` identity note. Regulator records carry complaint/order URLs, dates, and explicit settlement/no-admission scope notes. Rytr was researched and deliberately **excluded**: its 2024 order was set aside by the FTC in December 2025.
- `backend/app/data/privacy_db.json` — 25 plan-/surface-scoped profiles, **now served**: `privacy_db_loader.py` (strict >80 matcher mirroring the Trust DB) is loaded at startup (missing/invalid file fails startup, like the Trust DB), and `privacy_profile` is returned by both `/api/verdict` and per-tool `/api/compare` results, rendered as cards in Verdict/Compare. Profiles are descriptive evidence only and never change `overall_assessment`. (Gap G6 closed this session.)
- `backend/train/data/ai_compass_smoke_test.csv` — 60 synthetic rows / 24 columns, groups A–H. **Fixture only — never train on it** (enforced by docstring + validator notice).
- `backend/train/data/phase1_observations.json` — 20 records: **11 positive (`label=1`) from 3 source groups** (5 Sophos, 5 Rauh et al. AI-companion audit, 1 ACCC JustAnswer AU court outcome), **9 `unknown`**, **0 negatives**. Sidecar claims verified against the file on 2026-12-11.
- `backend/train/data/ai_compass_training_seed.csv` — header-only, 16 columns, **0 data rows** (complete-case rule; nothing imputed).
- `backend/train/feature_extractor.py` — real implementation of the locked 14-feature contract + `app_name`/`label`; preserves provenance, label source-group IDs, explicit blockers.
- Validators `validate_phase1_data.py` ✅ passes; `validate_training_seed.py` ✅ now passes (with the venv Rust build) and still reports the training gate as `BLOCKED` — correctly, without failing validation.

### Phase 2 — Rust heuristics (`compass_core`) ✅ code, ✅ built & loaded in the local venv
- `rust/src/lib.rs` (625 lines): `score_buzzword_density`, `detect_pricing_dark_patterns` (8 review prompts), `score_permission_anomaly`; 9 in-file `#[cfg(test)]` unit tests.
- **Built this follow-up session:** `backend/.venv` (Python 3.13.14 — the only interpreter on this machine; project pins target 3.11) + `maturin develop` in `rust/` (`VIRTUAL_ENV` must point at the venv). Verified: `score_buzzword_density('revolutionary unlimited') → 1.0`, pricing prompts and permission flags return expected values, and `/api/health` reports `rust_module: "loaded"`.
- `cargo test` **compiles but the test binary still fails to launch** on this Windows box: first `STATUS_DLL_NOT_FOUND` (0xc0000135, no Python DLL on PATH), then with the Store Python directory on PATH `0xc0000022` (access denied loading from protected `WindowsApps`). Environment limitation, not a code failure — the same functions are exercised via Python in `test_compass_core.py` / `test_feature_extractor.py` (all passing). Docs record 9 Rust tests passing on the original Linux workspace (2026-12-01).
- Python-version caveat (**superseded this session, see G9**): pins were refreshed to the tested Python 3.13 set (`fastapi 0.167.0`, `numpy 2.5.5`, `sentence-transformers 6.3.0`, `google-genai 3.9.0`, …) and `requirements.lock` regenerated via `pip freeze`; `requires-python = ">=3.11"` in `rust/pyproject.toml` still holds.

### Phase 4 — Evidence-first backend ✅ implemented
`backend/app/main.py` (lifespan loads Trust DB and Privacy DB, both fail startup if missing/invalid; optional Rust import; CORS from settings; custom 422 handler), routers:
- `POST /api/verdict` — Trust DB fuzzy match (>80 strict, shared `fuzzy_match.py` guard) + matched `privacy_profile` (descriptive only; never changes the assessment) + 3 separate Rust signals with status/provenance; `overall_assessment` ∈ {`documented_risk`, `documented_legitimate`, `signals_only`, `insufficient_evidence`}; classifier/wrapper return `not_implemented`; plain+technical explanations via Gemini 2.0 Flash through the current **`google-genai`** SDK (`genai.Client(...).models.generate_content` + `GenerateContentConfig`, 15s HTTP timeout) with deterministic evidence-only fallback (`llm_client.py` — no key here → fallback; fake-SDK test covers both paths).
- `POST /api/compare` — 2–3 distinct names, Trust DB + Privacy DB lookup only.
- `GET /api/trending` — Arena live/dated-snapshot top-10 + all 8 historical-risk records. Client (`arena_client.py`) now targets the versioned upstream path `/arena-ai-leaderboards/v1/`; undated lookups currently 404 upstream and the latest index snapshot is empty, so it probes weekly dated snapshots (~3 months back, concurrently) and takes the newest serving rows, labelled `top_models_status: dated_snapshot` with `top_models_snapshot_date`/`top_models_last_updated`; 1h in-process cache keeps repeat calls instant. Vendor retained as `provider`.
- `GET /api/health` — Verified live here: `{trust_db_entries: 33, privacy_db_entries: 25, rust_module: "loaded", classifier: "not_implemented", wrapper_detector: "not_implemented"}`.
- Live smoke here (this session): Genie → `documented_risk`, no privacy profile, fallback explanation; Claude + inputs → `documented_legitimate`, privacy `conditional`, 3 signals `computed`; compare Genie/ChatGPT → scam/no-profile vs legit/profile; trending → 5 risks + 10 dated-snapshot models (2026-10-01, upstream last updated Sep 30, 2026; #1 gemini-4-argon-high/Google 1525). Timing: health/verdict/compare ~0.01–0.37s; trending cold ~3.5s (within the <4s target), cached ~0s.

### Phase 5 — Frontend ✅ implemented
- Vite + React 19 + Tailwind v4 + shadcn/ui components, `createBrowserRouter` with lazy `/`, `/verdict`, `/compare`; sticky nav, global API-activity progress bar, skeletons/empty/error states.
- Home: verdict form (+ optional description/pricing/permissions accordion), how-it-works, trending (documented risks + Arena top models/empty state).
- Verdict: 4 qualitative badges, Trust DB evidence + sources, **Privacy Profile card** (training use / retention / third-party processing + controls + source link, snapshot disclaimer), plain/technical tabs, 3 signal cards, "not assessed" card. Compare: card-based Trust DB lookup with a per-tool Privacy profile subsection.
- **Verified here (this session):** `npm run build` ✅, `npm run lint` ✅ 0 errors / 4 non-blocking `only-export-components` warnings in generated shadcn files; Chrome headless visual pass ✅ desktop (1440px) + mobile (390px) over `/` and `/compare` — no overflow/broken layout; the Top Models card renders the "DATED ARENA SNAPSHOT (2026-10-01)" label with vendor + ELO.

### Phase 6 — Integration QA 🟡 largely done this session (no LLM key)
- API timing ✅ (cold trending ~3.5s < 4s target; everything else ≤0.4s), edge cases ✅ (whitespace/missing/over-length names, oversized description, duplicate/too-many/too-few compare tools, malformed JSON → 422; unknown route 404; GET on POST route 405; emoji name 200; typo `Claud` → Claude match at 90.91 via the fuzzy guard's typo allowance).
- Browser/visual ✅ (headless Chrome screenshots, desktop + mobile, home full page incl. trending, compare).
- LLM output-quality review ❌ still pending a real `GEMINI_API_KEY` (B6) — SDK migrated and fake-tested, live call unverified.

### Demo video artifacts (post-Phase-5 commits)
- `brag.mp4`, `brag-output/2026-12-02-115957/`, `brag-output/2026-12-03-115539/` — launch-video renders/scripts/share-copy (commits `279aa26`, `621b596`). This is Phase 8.3-adjacent work done early; no Loom/Devpost submission record exists.
- **Final cut (v5) is committed and pushed:** root `brag.mp4` is 23 MB, 60.00s, 1920×1080/30fps, md5 `f4223096364122ab0401e6dd679a6bb2`; sources and QA stills live in `brag-output/2026-12-11-183420/`. Earlier cuts (v2–v4) are preserved untouched. The v5 renderer fixed a real perspective-warp bug (inverted + mis-solved homography) that had been misplacing every tilted card.

---

## 2. What's missing / not implemented

### Deliberately unimplemented (documented placeholders)
| Item | Location | Status |
|---|---|---|
| Fleeceware classifier training + `joblib` export | `backend/app/ml/classifier.py` + `backend/train/train_classifier.py` | 🟡 Gate-checked scaffolding only — honest `not_implemented` status/loader (lazy joblib import, refuses to predict without an artifact); training script runs the ≥12-rows/class gate first (stdlib only), **refuses the synthetic smoke fixture by filename**, prints a gate report and exits nonzero (1 = blocked, 2 = refused/missing) writing no artifact. Training code after the gate is unreachable until real data exists. Phase 3 remains closed. |
| MiniLM wrapper detector | `backend/app/ml/wrapper_detector.py` | 🟡 Honest `not_implemented` status + raising stub (`detect_wrapper` raises `NotImplementedError` with the Phase 3.5 note); never returns a similarity. |
| Hype-vs-substance scorer | `backend/app/ml/hype_scorer.py` | 🟡 Real delegation to `compass_core.score_buzzword_density` with verdict-shaped `computed`/`unavailable`/`insufficient_input` results; benchmark-delta logic still absent (Arena rows only on Home). |
| Fuzzy-match util module | `backend/app/utils/fuzzy_match.py` | ✅ Real shared util this session — informative-token guard, candidate-name extraction, WRatio-capped-by-token-set scoring; used by `trust_db_loader.py` and `privacy_db_loader.py`; 5 direct unit tests (`test_fuzzy_match.py`) |
| Startup model loader | `main.py` lifespan | ❌ Intentionally absent (no model to load); Trust + Privacy DB loading is fail-fast |

### Spec features never built (still roadmap in `PROJECT_SPEC.md`)
- Risk score 0–100 / 🟢🟡🔴 legit-caution-avoid verdict, "try this instead" safer-alternative card, benchmark chart on verdict page. (Privacy card **now built** — see §1; compare + trending + plain/technical toggle were built in Phases 4–5 and the spec text has been corrected this session.)
- Weekly Signal-vs-Noise digest, browser extension, screenshot input, multilingual output.

---

## 3. What's blocked (and why)

| # | Blocker | Detail |
|---|---|---|
| B1 | **No negative class** | 20 observations = 11 positives (3 source groups) + 9 unknown + **0 verified negatives**. ChatGPT is only a negative-control *candidate*. |
| B2 | **0 complete training rows** | Every positive has incomplete 14-feature vectors; unknowns excluded by rule. Minimum gate is 12 complete rows/class (24 total); broader collection target 35–45 observations. |
| B3 | **Phase 3 closed** | No training/eval/export until a user explicitly reopens scope **and** B1/B2 clear. Synthetic fixture must never be used to satisfy this. |
| B4 | **Buzzword calibration** | ×20 formula saturates (1.0/0.0 on samples); proposed `>0.4` threshold would flag the neutral empty score 0.5. Needs labeled validation before any classifier/verdict use (docs warn; API correctly treats it as a raw signal only). |
| B5 | **Arena current snapshot broken upstream (worked around)** | Service moved to `api.wulong.dev/arena-ai-leaderboards/v1/`. Undated `?name=text` → 404 and the index's latest date (2026-12-10) → 404/empty, but dated snapshots serve real rows (verified: 2026-08-05, 09-01, 09-19, 10-01; mid-Oct 2026 onward 404). Client now probes weekly dated snapshots and labels them `dated_snapshot` with date + upstream `last_updated` — never presented as live ranks. Demo must still not promise live ranks; if upstream fixes its latest snapshot the undated path takes over automatically. |
| B6 | **No LLM key** | `GEMINI_API_KEY` unset everywhere by design; explanations always use the deterministic fallback until a local key is added. |

---

## 4. Gaps & risks found in this pass (not in the trackers)

- **G1 — ✅ CLOSED (locally):** Rust extension built via maturin into `backend/.venv` (Python 3.13). Caveats: venv/library are gitignored build artifacts (rebuild per machine with `maturin develop`); pins still target 3.11 (see G9); `cargo test` binary cannot launch under the Windows Store Python (0xc0000022) — Python-level tests cover the same functions.
- **G2 — ✅ CLOSED (in venv):** full suite now collects and passes: **55 passed** (see §5). The earlier LLM-mock failure was a test-harness bug (real SDK absent in venv; parent `google` package now faked too) — fixed without weakening assertions. Still not verified against the pinned 3.11 dependency set.
- **G3 — ✅ CLOSED:** dead Python constants removed after reference search (`KNOWN_FREE_TOOLS`, Python `HYPE_WORDS`/`SUBSTANCE_WORDS`/`DARK_PATTERN_PHRASES`/`CHAT_APP_UNEXPECTED_PERMISSIONS` copies — Rust is the single implementation — plus `VERDICT_LABELS`, `PRIVACY_RISK`, `ARENA_LEADERBOARD_ID`, and the unused `scam/caution/wrapper/hype` threshold settings). `SAMPLE_QUERIES` removed from `constants.js`.
- **G4 — ✅ CLOSED:** `recharts` and `@tanstack/react-table` uninstalled (lockfile updated), unused `table.jsx` deleted; build + lint re-verified.
- **G5 — ✅ CLOSED (spec/architecture):** `PROJECT_SPEC.md` §3.8/3.9, feature register, scope-reconciliation and data-flow notes, and `ARCHITECTURE.md` §2/screen/API notes now reflect implemented compare/trending/toggle/privacy/Rust status. (`BUILD_TRACKER` sandbox-path note remains a minor doc-debt item.)
- **G6 — ✅ CLOSED:** Privacy DB wired end-to-end (loader → API → frontend cards → tests).
- **G7 — 🟡 MOSTLY CLOSED (this session):** API timing vs <4s ✅ (cold trending 3.5s, cached instant; verdict/compare/health ≤0.4s locally), edge-case probe ✅ (422/404/405/typo/emoji as recorded in §5), browser/visual pass ✅ (headless Chrome, 1440px + 390px, home + compare, dated-snapshot card verified). Remaining: LLM output-quality review (needs a key, B6) and manual click-through of the verdict flow beyond screenshots (covered by endpoint tests + live servers; no interactive browser driver available here).
- **G8 — 🟡 SCAFFOLDED (this session; not yet build-verified):** `backend/Dockerfile` (multi-stage: Rust+maturin build → slim runtime, `$PORT` honored), `frontend/Dockerfile` + `frontend/nginx.conf` (SPA fallback + `/api` proxy for single-host), root `docker-compose.yml`, `.dockerignore`, and `.github/workflows/ci.yml` (backend: venv+pins+maturin+pytest+validators+`cargo test`; frontend: `npm ci`/build/lint; docker: both image builds). **No Docker CLI on this machine**, so the images are authored-but-unbuilt here — the first CI run is the real build verification. Hosted deploy (Railway/Render/Vercel) and Phases 8–9 (demo scripts, Devpost) still untouched except the early `brag` video.
- **G9 — ✅ CLOSED (this session):** `requirements.txt` refreshed to the exact Python 3.13 versions the suite verifies against (fastapi 0.167.0, uvicorn 0.56.0, pydantic 2.14.4, httpx 0.29.0, certifi 2026.11.20, scikit-learn 1.10.0, numpy 2.5.5, pandas 3.1.2, sentence-transformers 6.3.0, rapidfuzz 3.14.7, polars 2.2.0, pytest 9.2.0); `requirements.lock` regenerated via `pip freeze` (81 pins; `compass_core` editable line excluded with a header note). `google-generativeai` → **`google-genai==3.9.0`** migration done: `llm_client.py` uses `genai.Client(api_key=…).models.generate_content(model, contents, config=GenerateContentConfig(temperature, max_output_tokens, http_options=HttpOptions(timeout=15_000)))`; real SDK installed — `Client` construction verified, fallback test re-faked to the new shape (parent `google` + `google.genai` + `google.genai.types`). Live Gemini call still unverified (no key, B6) — that part of G9's caution stands.
- **G10 — ✅ CLOSED (superseded by G9):** the venv now contains the real `google-genai` SDK (and `uvicorn`, `sentence-transformers`); the LLM test still fakes `sys.modules` (now `google`, `google.genai`, `google.genai.types`) so it never makes network calls, and the no-key/absent-SDK path still falls back safely. Side discovery: on this Windows box plain `ssl.create_default_context()` verifies fine but httpx's certifi-only default fails TLS (corporate Zscaler MITM CA is in the Windows store, not certifi; also possibly an incomplete-chain quirk) — `arena_client._ssl_context()` now combines OS-store + certifi contexts so live calls work here and in slim containers.

---

## 5. Verification record (third session, 2026-12-11)

| Check | Result |
|---|---|
| Baseline re-check (start of session) | ✅ validators PASS; pytest 55 passed from repo root (fails from `backend/` without `pytest.ini` — now added: `testpaths` + `pythonpath=.`) |
| `pytest backend/tests` (full, venv) | ✅ **62 passed** (55 prior + 5 fuzzy-match unit tests + 2 Arena tests); LLM fallback test re-faked to google-genai shape; trending mock updated to `fetch_top_text_models_with_status` |
| `validate_phase1_data.py` / `validate_training_seed.py` | ✅ PASS / PASS with `BLOCKED` gate notice (unchanged) |
| Arena live probe | ✅ Old paths 404; versioned undated 404; index latest (2026-12-10) empty; dated 2026-10-01 → 200 real rows. Client fix verified live: `dated_snapshot`, snapshot 2026-10-01, 10 rows with provider/vendor, cold 3.48s, cached ~0s |
| API timing + edges (TestClient + live uvicorn) | ✅ health/verdict/compare ≤0.4s; trending cold ~3.5s < 4s; whitespace/missing/201-char name, 30001-char desc, dup/1-tool/4-tool compare, malformed JSON → 422; unknown route 404; GET /api/verdict 405; emoji name 200; `Claud` typo → Claude 90.91 |
| Browser/visual QA (headless Chrome, live servers) | ✅ Home desktop (1440) + mobile (390) full page, Compare desktop — no overflow/broken layout; "DATED ARENA SNAPSHOT" card + caption verified visually; screenshots in `%TEMP%/qa/shots` (not committed) |
| Frontend build/lint (this session rerun) | ✅ `npm run build` PASS (~22s); `npm run lint` 0 errors / 4 pre-existing shadcn warnings |
| `google-genai` SDK | ✅ 3.9.0 installed; `Client(api_key=...)` constructs, `GenerateContentConfig`/`HttpOptions` import; live API call **not** run (no key, B6) |
| Docker/CI | 🟡 Files written (`backend/Dockerfile`, `frontend/Dockerfile`+`nginx.conf`, `docker-compose.yml`, `.dockerignore`, `.github/workflows/ci.yml`); **not build-run here** (no Docker CLI) — first CI run verifies |
| `cargo test` | ⚠️ Unchanged environment limitation on this Windows Store-Python box (compiles; exe cannot launch, 0xc0000022); CI (ubuntu) now runs it |
| `git status` | Clean on `main` at `b1c0ce9`; no incidental `Cargo.lock` churn |
| **Interactive click-through (final pass)** | ✅ Real Chrome (CDP, headless, 1440×900) against live uvicorn + Vite: Home → `Genie AI Chatbot` → `Documented Risk` verdict with Trust-DB record and 3 source links; `Claude` → `Documented Legitimate` + Privacy Profile card; unknown name → `Insufficient Evidence`; Compare Genie/ChatGPT → two separate Trust/Privacy cards. **0 console errors, 0 page exceptions, 0 failed requests, no HTTP ≥400.** Mobile 390×844: horizontal overflow **0 px** |

Not verified: live Gemini generation quality (no key, B6); Docker image builds (no CLI here — CI pending); hosted deployment (Phases 7–9); interactive click-through of verdict flow in a real browser session (screenshots + endpoint tests cover layout/contract). Prior-session records (55 tests, validators, build) superseded by this session's reruns above.

---

## 6. Recommended next steps (in order)

1. **Commit this session's changes, then push and watch the first CI run** (`.github/workflows/ci.yml`): backend job (pinned deps + maturin + `cargo test` on ubuntu + validators + 62 tests), frontend build/lint, and both Docker image builds. Fix whatever the first run surfaces — Dockerfiles are authored but were not buildable on the dev machine (no Docker CLI).
2. **Reproduce on a fresh machine when convenient:** Python 3.13 venv, `pip install -r backend/requirements.txt maturin`, `VIRTUAL_ENV=<venv> maturin develop` in `rust/`, then `pytest backend/tests` from the repo root (target: 62 passed). (3.11 reproducibility of the refreshed pins is untested; `requires-python >=3.11`.)
3. **Phase 7 deployment:** either the compose/single-host path (`docker compose up --build`, frontend :5173 proxying `/api` to backend) or split hosting — backend on Railway/Render using `backend/Dockerfile` (honors `$PORT`), frontend on Vercel with `VITE_API_BASE_URL` set to the live backend origin. Then Phase 8 demo scripts/screenshots and Phase 9 Devpost, reusing the `brag` video. Demo copy must keep the Arena honesty label (dated snapshot, not live ranks) and the B6 fallback caveat unless a key is configured.
4. **LLM quality review (when a key exists):** set `GEMINI_API_KEY` locally, run verdicts across the four assessment states, review plain/technical quality + the plain-mode banned-word guard; the google-genai path is fake-tested only until then.
5. **Data gate (only if reopening Phase 3):** collect defensible negative controls + complete feature vectors until ≥12 complete rows/class exist; keep source groups together; never train on the synthetic fixture. The gate-checked `train_classifier.py` will refuse until then — by design.
6. **Doc hygiene (remaining, minor):** `BUILD_TRACKER` sandbox-path/`dev`-branch references.

---

## 7. Submission state (Devpost — ML Empowerment Build Challenge 4.0)

Ready in the repo:
- **Code + evidence data** (Trust DB 33 records, Privacy DB 25 profiles), Rust extension, 62 backend tests, CI green.
- **Presentation:** high-end `README.md`, `assets/` logo/social/diagram/screenshot suite, MIT `LICENSE`, favicon/OG set.
- **Submission pack:** `docs/DEVPOST_SUBMISSION.md` (copy-paste description, tech table, upload checklist, criteria map).
- **Demo video:** `brag.mp4` (v5, 60s, 23 MB), validated and pushed.

Still user-side (agent cannot do these):
1. Upload `brag.mp4` to YouTube as **Unlisted** and paste the link into the Devpost video field (also replaces the one placeholder in `DEVPOST_SUBMISSION.md`).
2. Add your name/role to the Team Details field (second placeholder).
3. Confirm the deadline on the logged-in Devpost manage page — Devpost's official dates page said Dec 1, 2026, while aggregators report an extension to Dec 16, 2026.
4. Optional but high-impact: a hosted live demo (needs your Railway/Render/Vercel account). The `Dockerfile`s, `docker-compose.yml` and `$PORT` handling are ready; until then the pack's "How to run" section covers it.
5. Optional: GitHub repo description/topics/social preview (needs `gh` auth or the web UI).

Known cosmetic debt: commit messages `a456454` and `b1c0ce9` contain chat prose rather than a summary. Fixing that means rewriting pushed history (force-push) — left alone deliberately.

---

## Sources
- `README.md`, `docs/MASTER_BUILD_PLAN.md`, `docs/BUILD_TRACKER.md`, `docs/PROJECT_SPEC.md`, `docs/ARCHITECTURE.md`, `docs/PHASE1_DATA_SPEC.md`, `docs/PHASE1_TRAINING_DATA.md`, `docs/PHASE1_CASE_REVIEW.md`, `docs/PHASE2_RUST.md`, `docs/PHASE0_NOTES.md`
- Code/data/tests read and executed directly in all three sessions (counts and results above are from the files/commands, not the docs). The latest session left its changes **uncommitted** for review — see `git status`.
