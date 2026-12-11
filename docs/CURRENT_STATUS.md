# AI Compass — Current Status

**Snapshot date:** 2026-12-11 (verified on this Windows machine; backend/frontend/Rust sources as committed on `main`)
**HEAD commit:** `621b596` — "video works pushed..."
**One-line summary:** Phases 0–2 and 4–5 are implemented and the evidence-first prototype actually runs end-to-end (Genie → documented risk, Claude → identity-only). Phase 3 (ML training) is closed unimplemented by design, Phase 1 data is collected but untrainable (0 complete binary rows, 0 negative labels), and Phases 6–9 (integration QA, deployment, demo/submission) are not done. The main integration gap on a fresh machine is the unbuilt Rust Python extension.

---

## 1. What's done

### Phase 0 — Bootstrap ✅
- Monorepo: `backend/` (FastAPI), `frontend/` (Vite + React), `rust/` (PyO3), `docs/`.
- Pinned `backend/requirements.txt` + `requirements.lock`; frontend `package-lock.json` committed.
- `.env.example` templates in backend/frontend; no real secret committed. (This machine currently has **no** `backend/.env` or `frontend/.env` — recreated from the examples.)

### Phase 1 — Data layer ✅ (contract + evidence seed; see blockers §4)
- `backend/app/data/trust_db.json` — **verified counts:** 5 historical Sophos-reported scam records, 25 official-product identity records (`risk_status: not_assessed`), 10-ID dark-pattern taxonomy DP01–DP10, unresolved `ChatGenie Pro` identity note.
- `backend/app/data/privacy_db.json` — 25 plan-/surface-scoped profiles **collected but not served by any API** (only referenced in `config.py`; see gap G6).
- `backend/train/data/ai_compass_smoke_test.csv` — 60 synthetic rows / 24 columns, groups A–H. **Fixture only — never train on it** (enforced by docstring + validator notice).
- `backend/train/data/phase1_observations.json` — 20 records: **11 positive (`label=1`) from 3 source groups** (5 Sophos, 5 Rauh et al. AI-companion audit, 1 ACCC JustAnswer AU court outcome), **9 `unknown`**, **0 negatives**. Sidecar claims verified against the file on 2026-12-11.
- `backend/train/data/ai_compass_training_seed.csv` — header-only, 16 columns, **0 data rows** (complete-case rule; nothing imputed).
- `backend/train/feature_extractor.py` — real implementation of the locked 14-feature contract + `app_name`/`label`; preserves provenance, label source-group IDs, explicit blockers.
- Validators `validate_phase1_data.py` ✅ passes here; `validate_training_seed.py` ⚠️ passes only once `compass_core` is importable (it imports `feature_extractor`).

### Phase 2 — Rust heuristics (`compass_core`) ✅ code, ⚠️ not built here
- `rust/src/lib.rs` (625 lines): `score_buzzword_density`, `detect_pricing_dark_patterns` (8 review prompts), `score_permission_anomaly`; 9 in-file `#[cfg(test)]` unit tests.
- Verified here: `cargo test` **compiles but the test binary fails to launch** on this Windows box (`STATUS_DLL_NOT_FOUND` 0xc0000135 — Python DLL not on PATH for the test exe). Docs record 9 Rust + 9 Python tests passing on the original Linux workspace (2026-12-01).
- `maturin develop` has **not** been run into this machine's Python 3.13, so `import compass_core` fails. Impact: API runs with Rust signals `unavailable` (by design), but 3 test files + the seed validator can't collect (§5).

### Phase 4 — Evidence-first backend ✅ implemented
`backend/app/main.py` (lifespan loads Trust DB, fails startup if missing/invalid; optional Rust import; CORS from settings; custom 422 handler), routers:
- `POST /api/verdict` — Trust DB fuzzy match (>80 strict, token-overlap guard in `trust_db_loader.py`) + 3 separate Rust signals with status/provenance; `overall_assessment` ∈ {`documented_risk`, `documented_legitimate`, `signals_only`, `insufficient_evidence`}; classifier/wrapper placeholders return `not_implemented`; plain+technical explanations via Gemini 2.0 Flash with deterministic evidence-only fallback (`llm_client.py` — no key here → fallback).
- `POST /api/compare` — 2–3 distinct names, Trust DB lookup only.
- `GET /api/trending` — Arena top-10 attempt (degrades to empty, no stale cache) + all 5 historical-risk records.
- `GET /api/health` — Verified live here: `{trust_db_entries: 30, rust_module: "unavailable", classifier: "not_implemented", wrapper_detector: "not_implemented"}`.
- Live smoke here: Genie verdict → `documented_risk` (0 signals computed — Rust missing), trending → 5 risks + Arena unavailable.

### Phase 5 — Frontend ✅ implemented
- Vite + React 19 + Tailwind v4 + shadcn/ui components, `createBrowserRouter` with lazy `/`, `/verdict`, `/compare`; sticky nav, global API-activity progress bar, skeletons/empty/error states.
- Home: verdict form (+ optional description/pricing/permissions accordion), how-it-works, trending (documented risks + Arena top models/empty state).
- Verdict: 4 qualitative badges, Trust DB evidence + sources, plain/technical tabs, 3 signal cards, "not assessed" card. Compare: card-based Trust DB lookup only.
- **Verified here:** `npm run build` ✅ (route chunks split, ~26s), `npm run lint` ✅ 0 errors / 4 non-blocking `only-export-components` warnings in generated shadcn files.

### Demo video artifacts (post-Phase-5 commits)
- `brag.mp4`, `brag-output/2026-12-02-115957/`, `brag-output/2026-12-03-115539/` — launch-video renders/scripts/share-copy (commits `279aa26`, `621b596`). This is Phase 8.3-adjacent work done early; no Loom/Devpost submission record exists.

---

## 2. What's missing / not implemented

### Deliberately unimplemented (documented placeholders)
| Item | Location | Status |
|---|---|---|
| Fleeceware classifier training + `joblib` export | `backend/app/ml/classifier.py` (1-line docstring), `backend/train/train_classifier.py` (1-line docstring), `backend/app/ml/models/` empty (`.gitkeep` only) | ❌ Not implemented — Phase 3 closed without training |
| MiniLM wrapper detector | `backend/app/ml/wrapper_detector.py` | ❌ Not implemented |
| Hype-vs-substance scorer | `backend/app/ml/hype_scorer.py` | ❌ Placeholder; hype is only the Rust buzzword signal + Arena ranks on Home |
| Fuzzy-match util module | `backend/app/utils/fuzzy_match.py` | ❌ Placeholder — real matching lives in `trust_db_loader.py` |
| Startup model loader | `main.py` lifespan | ❌ Intentionally absent (no model to load) |

### Spec features never built (still roadmap in `PROJECT_SPEC.md`)
- Risk score 0–100 / 🟢🟡🔴 legit-caution-avoid verdict, "try this instead" safer-alternative card, benchmark chart on verdict page, privacy card in verdict/compare (privacy DB exists but is never queried — gap G6).
- Weekly Signal-vs-Noise digest, browser extension, screenshot input, multilingual output. (Compare + trending + plain/technical toggle **were** built in Phases 4–5 despite the spec calling them future — spec is stale there.)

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

- **G1 — Rust extension not built on this machine (biggest integration gap).** No `backend/.venv`, no `rust/target/`, Python here is **3.13.14** (project pins 3.11) and Node is **v24.13.0** (docs say 20.20.2). Until `pip install maturin && maturin develop` runs in a 3.11 venv, Rust signals are `unavailable` and 3 test files + `validate_training_seed.py` fail at import. `cargo test` also needs the Python DLL findable on Windows.
- **G2 — Full test suite can't pass here:** `pytest backend/tests` errors on collection (`test_compass_core`, `test_feature_extractor`, `test_validate_training_seed` import `compass_core`). Only `test_api_endpoints.py` ran: **13 passed, 1 skipped** (this session). Docs claim 51 passed on the original Linux workspace (2026-12-01) — not re-verified here.
- **G3 — Dead/unused code:** `frontend/src/lib/constants.js` `SAMPLE_QUERIES` defined, never imported; `config.py` `KNOWN_FREE_TOOLS`/`VERDICT_LABELS`/`PRIVACY_RISK` unused by routers; `classify`/threshold settings (`SCAM_THRESHOLD` etc.) unused now that the qualitative assessment replaced scores. Harmless, but stale.
- **G4 — Unused frontend deps:** `recharts`, `@tanstack/react-table`, `table.jsx` installed (from the proposal) but Compare explicitly avoids tables/charts. Bundle/build fine.
- **G5 — Stale docs:** `PROJECT_SPEC.md` §3.8/3.9 and `ARCHITECTURE.md` still say compare/trending/toggle are "planned, not implemented" — they are built. `BUILD_TRACKER` references the sandbox path `/home/user/ai-compass` and a `dev` branch that may not exist here (only `main` checked out; `git status` clean).
- **G6 — Privacy DB orphaned:** 25 profiles collected in Phase 1, but no router/loader reads `privacy_db_path`. Privacy is a spec feature (card) with data ready and zero wiring.
- **G7 — Phase 6 QA not done:** no automated browser/visual pass, no <4s response-time check, no LLM output-quality review (no key), edge cases only via endpoint tests.
- **G8 — No deployment:** no Dockerfile/CI config in repo; Phases 7–9 (Railway/Render + Vercel, demo scripts, Devpost) untouched except the early `brag` video.
- **G9 — Requirements drift risk:** `requirements.txt` pins `sentence-transformers`, `scikit-learn`, `polars` for the unbuilt Phase 3 — installs fine, but bloats setup; `google-generativeai` is the deprecated SDK name (works, pinned 0.8.3).

---

## 5. Verification record (this session, 2026-12-11)

| Check | Result |
|---|---|
| Data counts (trust_db / privacy_db / observations / CSVs) | ✅ 5 scams + 25 legit + 10 taxonomy; 25 privacy profiles; 20 obs (11 pos / 9 unk / 0 neg, 3 source groups); seed CSV 1 line (header), smoke CSV 61 lines/24 cols |
| `validate_phase1_data.py` | ✅ PASS (fixture + both JSON DBs) |
| `validate_training_seed.py` | ❌ Blocked — `ModuleNotFoundError: compass_core` (G1) |
| `pytest backend/tests/test_api_endpoints.py` | ✅ 13 passed, 1 skipped |
| `pytest backend/tests` (full) | ❌ 3 collection errors, all `compass_core` import (G1) |
| FastAPI TestClient smoke (health/verdict Genie/compare/trending) | ✅ All 200; correct qualitative values; Rust `unavailable`; Arena empty (B5); explanation source `fallback` (B6) |
| `npm run build` (frontend) | ✅ Built in ~26s, route-split chunks |
| `npm run lint` | ✅ 0 errors, 4 pre-existing shadcn `only-export-components` warnings |
| `cargo test` | ⚠️ Compiles; test exe fails to launch on Windows (`STATUS_DLL_NOT_FOUND`) — needs Python DLL on PATH |
| `git status` | Clean tree on `main`, HEAD `621b596` |

---

## 6. Recommended next steps (in order)

1. **Make it reproducible here:** create `backend/.venv` with Python 3.11, `pip install -r requirements.txt maturin`, `maturin develop` in `rust/` → unblocks full pytest (target: 51 passed), `validate_training_seed.py`, and real Rust signals in the UI. On Windows, add the venv's Python dir to PATH for `cargo test`.
2. **Phase 6 QA:** browser pass over `/`, `/verdict`, `/compare` (incl. mobile widths per §5.8 CSS), gibberish/partial-match edge cases, response-time check vs the <4s target, LLM quality review once a key exists.
3. **Decide on privacy wiring (G6):** either surface `privacy_db.json` in verdict/compare or explicitly descope it — data is ready, wiring is small.
4. **Data gate (only if reopening Phase 3):** collect defensible negative controls + complete feature vectors until ≥12 complete rows/class exist; keep source groups together; never train on the synthetic fixture.
5. **Phase 7 deployment:** backend (Railway/Render — verify Rust build support) + frontend (Vercel), set `VITE_API_BASE_URL` to the live origin; then Phase 8 demo scripts/screenshots and Phase 9 Devpost, reusing the `brag` video.
6. **Doc hygiene:** update `PROJECT_SPEC.md`/`ARCHITECTURE.md` stale "planned" claims and prune or use the dead constants/deps (G3/G4/G5).

---

## Sources
- `README.md`, `docs/MASTER_BUILD_PLAN.md`, `docs/BUILD_TRACKER.md`, `docs/PROJECT_SPEC.md`, `docs/ARCHITECTURE.md`, `docs/PHASE1_DATA_SPEC.md`, `docs/PHASE1_TRAINING_DATA.md`, `docs/PHASE1_CASE_REVIEW.md`, `docs/PHASE2_RUST.md`, `docs/PHASE0_NOTES.md`
- Code/data/tests read directly this session (counts above are from the files, not the docs).
