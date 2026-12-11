# AI Compass — Current Status

**Snapshot date:** 2026-12-11 (follow-up session; backend/frontend/Rust sources as committed on `main` plus this session's uncommitted changes)
**HEAD commit:** `6379fdf` — "docs: Created docs/CURRENT_STATUS.md..."
**One-line summary:** Phases 0–2 and 4–5 are implemented and the evidence-first prototype runs end-to-end (Genie → documented risk, Claude → identity-only, both with a scoped Privacy DB profile now served). Phase 3 (ML training) remains closed by design — now with honest gate-checked scaffolding that refuses to train — and Phase 1 data is still untrainable (0 complete binary rows, 0 negative labels). The Rust extension is now built and loaded in the local venv. Phases 6–9 (integration QA, deployment, demo/submission) are not done.

---

## 1. What's done

### Phase 0 — Bootstrap ✅
- Monorepo: `backend/` (FastAPI), `frontend/` (Vite + React), `rust/` (PyO3), `docs/`.
- Pinned `backend/requirements.txt` + `requirements.lock`; frontend `package-lock.json` committed.
- `.env.example` templates in backend/frontend; no real secret committed. (This machine currently has **no** `backend/.env` or `frontend/.env` — recreated from the examples.)

### Phase 1 — Data layer ✅ (contract + evidence seed; see blockers §4)
- `backend/app/data/trust_db.json` — **verified counts:** 5 historical Sophos-reported scam records, 25 official-product identity records (`risk_status: not_assessed`), 10-ID dark-pattern taxonomy DP01–DP10, unresolved `ChatGenie Pro` identity note.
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
- Python-version caveat: pinned `numpy==1.26.4` has no cp313 wheel and no compiler exists here, so the venv uses newer wheels (numpy 2.5.5, scikit-learn 1.10.0, polars 2.2.0). `requirements.txt` pins are unchanged (3.11 target) — a pin refresh for modern Python is a separate, deliberate change.

### Phase 4 — Evidence-first backend ✅ implemented
`backend/app/main.py` (lifespan loads Trust DB and Privacy DB, both fail startup if missing/invalid; optional Rust import; CORS from settings; custom 422 handler), routers:
- `POST /api/verdict` — Trust DB fuzzy match (>80 strict, token-overlap guard in `trust_db_loader.py`) + matched `privacy_profile` (descriptive only; never changes the assessment) + 3 separate Rust signals with status/provenance; `overall_assessment` ∈ {`documented_risk`, `documented_legitimate`, `signals_only`, `insufficient_evidence`}; classifier/wrapper return `not_implemented`; plain+technical explanations via Gemini 2.0 Flash with deterministic evidence-only fallback (`llm_client.py` — no key here → fallback).
- `POST /api/compare` — 2–3 distinct names, Trust DB + Privacy DB lookup only.
- `GET /api/trending` — Arena top-10 attempt (degrades to empty, no stale cache) + all 5 historical-risk records.
- `GET /api/health` — Verified live here: `{trust_db_entries: 30, privacy_db_entries: 25, rust_module: "loaded", classifier: "not_implemented", wrapper_detector: "not_implemented"}`.
- Live smoke here: Genie → `documented_risk`, no privacy profile, fallback explanation; Claude + inputs → `documented_legitimate`, privacy profile `conditional`, all 3 Rust signals `computed`; compare Genie/ChatGPT → scam/no-profile vs legit/profile; trending → 5 risks + Arena `unavailable_or_empty`.

### Phase 5 — Frontend ✅ implemented
- Vite + React 19 + Tailwind v4 + shadcn/ui components, `createBrowserRouter` with lazy `/`, `/verdict`, `/compare`; sticky nav, global API-activity progress bar, skeletons/empty/error states.
- Home: verdict form (+ optional description/pricing/permissions accordion), how-it-works, trending (documented risks + Arena top models/empty state).
- Verdict: 4 qualitative badges, Trust DB evidence + sources, **Privacy Profile card** (training use / retention / third-party processing + controls + source link, snapshot disclaimer), plain/technical tabs, 3 signal cards, "not assessed" card. Compare: card-based Trust DB lookup with a per-tool Privacy profile subsection.
- **Verified here:** `npm run build` ✅ (route chunks split, ~26s), `npm run lint` ✅ 0 errors / 4 non-blocking `only-export-components` warnings in generated shadcn files.

### Demo video artifacts (post-Phase-5 commits)
- `brag.mp4`, `brag-output/2026-12-02-115957/`, `brag-output/2026-12-03-115539/` — launch-video renders/scripts/share-copy (commits `279aa26`, `621b596`). This is Phase 8.3-adjacent work done early; no Loom/Devpost submission record exists.

---

## 2. What's missing / not implemented

### Deliberately unimplemented (documented placeholders)
| Item | Location | Status |
|---|---|---|
| Fleeceware classifier training + `joblib` export | `backend/app/ml/classifier.py` + `backend/train/train_classifier.py` | 🟡 Gate-checked scaffolding only — honest `not_implemented` status/loader (lazy joblib import, refuses to predict without an artifact); training script runs the ≥12-rows/class gate first (stdlib only), **refuses the synthetic smoke fixture by filename**, prints a gate report and exits nonzero (1 = blocked, 2 = refused/missing) writing no artifact. Training code after the gate is unreachable until real data exists. Phase 3 remains closed. |
| MiniLM wrapper detector | `backend/app/ml/wrapper_detector.py` | 🟡 Honest `not_implemented` status + raising stub (`detect_wrapper` raises `NotImplementedError` with the Phase 3.5 note); never returns a similarity. |
| Hype-vs-substance scorer | `backend/app/ml/hype_scorer.py` | 🟡 Real delegation to `compass_core.score_buzzword_density` with verdict-shaped `computed`/`unavailable`/`insufficient_input` results; benchmark-delta logic still absent (Arena rows only on Home). |
| Fuzzy-match util module | `backend/app/utils/fuzzy_match.py` | ❌ Placeholder — real matching lives in `trust_db_loader.py` / `privacy_db_loader.py` |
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
| B5 | **Live Arena leaderboard empty** | Endpoint returned no text rows during implementation and again in this session's smoke test. Trending degrades gracefully; demo must not promise live ranks. Upstream path/schema still unverified (`arena_client.py` tries singular then plural index). |
| B6 | **No LLM key** | `GEMINI_API_KEY` unset everywhere by design; explanations always use the deterministic fallback until a local key is added. |

---

## 4. Gaps & risks found in this pass (not in the trackers)

- **G1 — ✅ CLOSED (locally):** Rust extension built via maturin into `backend/.venv` (Python 3.13). Caveats: venv/library are gitignored build artifacts (rebuild per machine with `maturin develop`); pins still target 3.11 (see G9); `cargo test` binary cannot launch under the Windows Store Python (0xc0000022) — Python-level tests cover the same functions.
- **G2 — ✅ CLOSED (in venv):** full suite now collects and passes: **55 passed** (see §5). The earlier LLM-mock failure was a test-harness bug (real SDK absent in venv; parent `google` package now faked too) — fixed without weakening assertions. Still not verified against the pinned 3.11 dependency set.
- **G3 — ✅ CLOSED:** dead Python constants removed after reference search (`KNOWN_FREE_TOOLS`, Python `HYPE_WORDS`/`SUBSTANCE_WORDS`/`DARK_PATTERN_PHRASES`/`CHAT_APP_UNEXPECTED_PERMISSIONS` copies — Rust is the single implementation — plus `VERDICT_LABELS`, `PRIVACY_RISK`, `ARENA_LEADERBOARD_ID`, and the unused `scam/caution/wrapper/hype` threshold settings). `SAMPLE_QUERIES` removed from `constants.js`.
- **G4 — ✅ CLOSED:** `recharts` and `@tanstack/react-table` uninstalled (lockfile updated), unused `table.jsx` deleted; build + lint re-verified.
- **G5 — ✅ CLOSED (spec/architecture):** `PROJECT_SPEC.md` §3.8/3.9, feature register, scope-reconciliation and data-flow notes, and `ARCHITECTURE.md` §2/screen/API notes now reflect implemented compare/trending/toggle/privacy/Rust status. (`BUILD_TRACKER` sandbox-path note remains a minor doc-debt item.)
- **G6 — ✅ CLOSED:** Privacy DB wired end-to-end (loader → API → frontend cards → tests).
- **G7 — Phase 6 QA not done:** no automated browser/visual pass, no <4s response-time check, no LLM output-quality review (no key), edge cases only via endpoint tests.
- **G8 — No deployment:** no Dockerfile/CI config in repo; Phases 7–9 (Railway/Render + Vercel, demo scripts, Devpost) untouched except the early `brag` video.
- **G9 — Requirements drift risk (open):** `requirements.txt` pins (Python 3.11 target) were not refreshed; local verification used a 3.13 venv with newer wheels because pinned numpy has no cp313 wheel and no compiler is installed here. `sentence-transformers`/`scikit-learn`/`polars` remain for the gated Phase 3. `google-generativeai` is the deprecated SDK name (works, pinned 0.8.3; migrating to `google-genai` is unverifiable without an API key — deferred deliberately). The venv is gitignored; a fresh clone still needs the maturin build step documented in §6.1.
- **G10 — `google-generativeai` absent in this venv:** by design the LLM test fakes both `google` and `google.generativeai` sys.modules entries; the real (optional) path still falls back safely when the SDK or key is missing. Install the pinned SDK only where LLM explanations are actually wanted.

---

## 5. Verification record (follow-up session, 2026-12-11)

| Check | Result |
|---|---|
| Data counts (trust_db / privacy_db / observations / CSVs) | ✅ 5 scams + 25 legit + 10 taxonomy; 25 privacy profiles; 20 obs (11 pos / 9 unk / 0 neg, 3 source groups); seed CSV 1 line (header), smoke CSV 61 lines/24 cols |
| `validate_phase1_data.py` | ✅ PASS (fixture + both JSON DBs) |
| `validate_training_seed.py` | ✅ PASS with Rust built; prints `BLOCKED` training-gate notice (0 complete rows) — validation passes, training correctly blocked |
| `pytest backend/tests` (full, venv) | ✅ **55 passed** (pipefail so failures surface); includes 4 new privacy tests + fixed LLM-fallback harness test |
| `py_compile` (all touched Python) | ✅ OK |
| `train_classifier.py` gate | ✅ Seed → exit 1 `BLOCKED` (0 rows/class), no artifact; smoke fixture → exit 2 `REFUSED`; ML status helpers report `not_implemented` honestly; `score_hype` computes 1.0 via Rust |
| FastAPI TestClient smoke (health/verdict×2/compare/trending, real Rust) | ✅ All 200; health `rust_module: loaded`, privacy entries 25; Claude privacy `conditional` + 3 signals computed; Genie documented-risk/no-profile; Arena `unavailable_or_empty` (B5); explanations `fallback` (B6) |
| `npm run build` (frontend) | ✅ PASS (after privacy cards + dep removal) |
| `npm run lint` | ✅ 0 errors, 4 pre-existing shadcn warnings |
| `cargo test` | ⚠️ Compiles; test exe cannot launch on this Windows Store-Python box (0xc0000135 → 0xc0000022 with DLL dir on PATH) — environment limitation; equivalent Python tests pass |
| `git status` | Uncommitted follow-up changes on `main` (see §6); incidental `rust/Cargo.lock` churn reverted |

Not verified: pinned Python 3.11 dependency set; live Gemini (no key, B6); live Arena rows (B5); browser/visual QA (G7); Docker (CLI absent here — no Dockerfile added rather than ship an untested one).

---

## 6. Recommended next steps (in order)

1. **Reproduce the build on a fresh machine:** Python 3.11 venv (project pins), `pip install -r requirements.txt maturin`, then in `rust/`: `VIRTUAL_ENV=<venv> maturin develop` → full pytest (target: 55 passed), `validate_training_seed.py`, real Rust signals. On Windows also add the Python install dir to PATH for `cargo test` (Store Python may still block DLL loading — use a python.org install there). Decide deliberately whether to refresh pins for Python 3.13+ (G9).
2. **Phase 6 QA:** browser pass over `/`, `/verdict`, `/compare` (incl. mobile widths per §5.8 CSS), gibberish/partial-match edge cases, response-time check vs the <4s target, LLM quality review once a key exists.
3. **Data gate (only if reopening Phase 3):** collect defensible negative controls + complete feature vectors until ≥12 complete rows/class exist; keep source groups together; never train on the synthetic fixture. The gate-checked `train_classifier.py` will refuse until then — by design.
4. **Phase 7 deployment:** backend (Railway/Render — verify Rust build support; no Dockerfile exists yet and none could be tested here — no Docker CLI) + frontend (Vercel), set `VITE_API_BASE_URL` to the live origin; then Phase 8 demo scripts/screenshots and Phase 9 Devpost, reusing the `brag` video.
5. **Doc hygiene (remaining):** `BUILD_TRACKER` sandbox-path/`dev`-branch references; consider migrating `google-generativeai` → `google-genai` once a key is available to verify against (G9).

---

## Sources
- `README.md`, `docs/MASTER_BUILD_PLAN.md`, `docs/BUILD_TRACKER.md`, `docs/PROJECT_SPEC.md`, `docs/ARCHITECTURE.md`, `docs/PHASE1_DATA_SPEC.md`, `docs/PHASE1_TRAINING_DATA.md`, `docs/PHASE1_CASE_REVIEW.md`, `docs/PHASE2_RUST.md`, `docs/PHASE0_NOTES.md`
- Code/data/tests read and executed directly in both sessions (counts and results above are from the files/commands, not the docs). This follow-up session left its changes **uncommitted** for review — see `git status`.
