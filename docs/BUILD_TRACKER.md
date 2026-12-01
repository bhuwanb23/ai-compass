# AI Compass — Build & Decision Tracker

**Current work:** Phase 0 — Project Bootstrap.  
**Workspace repository:** `/home/user/ai-compass`.  
**Status:** Scaffold and environment checks are being performed; see the Phase 0 section below. Later phases remain unstarted unless explicitly checked.

## Phase 0 status

| Item | Status | Evidence / notes |
|---|---|---|
| 0.1 Monorepo skeleton | In progress | `backend/`, `frontend/`, `rust/`, and `docs/` are being scaffolded. |
| 0.2 Git + ignore + branches | In progress | Git availability confirmed; repository initialization/branch setup to be verified. No user identity will be assumed for commits. |
| 0.3 Python environment | Blocked / checking | Host has Python 3.13.18; Python 3.11 was not found initially. Pinned requirements include NumPy 1.26.4, so use a compatible Python version or explicitly update the dependency baseline. |
| 0.4 Node environment | In progress | Host has Node 20.20.2 / npm 10.8.2; Vite React scaffold is being created. |
| 0.5 Rust + maturin | Blocked / checking | `rustc`, `cargo`, and `maturin` were not found initially. |
| 0.6 Environment examples | In progress | Create tracked `.env.example` files only; no real keys supplied, so real `.env` files are not populated. |
| 0.7 Shared configuration | In progress | Python config and frontend constants scaffolded; backend probability thresholds are 0–1, UI thresholds are 0–100. |

## Phase 0 completion checklist

- [ ] 0.1 Folder structure and placeholder files are present.
- [ ] 0.2 Git initialized on `main`; `.gitignore` present; `dev` branch established without using an unprovided personal identity.
- [ ] 0.3 Python 3.11 venv created; requirements install and imports pass.
- [ ] 0.4 Vite dependencies install; `npm run build` and dev server work.
- [ ] 0.5 Rust stable toolchain and maturin available; Rust extension builds and imports.
- [ ] 0.6 `.env.example` files are tracked; secrets remain out of Git.
- [ ] 0.7 Config/constants import successfully and threshold semantics are consistent.

## Phase 0 notes to preserve

- `pydantic-settings` is required by `backend/app/utils/config.py`; it is included in `requirements.txt`.
- `httpx` appears once in the requirements file.
- `.env.example` is tracked; real `.env` files are ignored and are not created with fake credentials.
- Frontend calls use relative `/api` by default so the Vite proxy can forward requests to the backend.
- Backend thresholds use normalized probabilities (0.35/0.65); the UI displays 35/65. Canonical verdict values are `legit`, `caution`, and `avoid`.
- The current sandbox does not initially provide Python 3.11 or Rust. Any environment installation should be recorded with its final version and smoke-test result.

## Remaining phases

Track execution in [`MASTER_BUILD_PLAN.md`](MASTER_BUILD_PLAN.md). Phase 1–9 are not marked complete here. The original approximately 12-hour v1 schedule is historical; the current master plan is the source of phase order.
