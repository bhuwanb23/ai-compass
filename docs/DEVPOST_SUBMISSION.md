# Devpost Submission Pack — AI Compass

> Copy-paste source for the ML Empowerment Build Challenge 4.0 submission.
> Fields below map 1:1 to the Devpost form: Title, Tagline, Description
> (Problem / Solution / Key Features / Technologies / Target Users),
> Project Files, Repository + Try-it links, Team Details.

---

## Project Title

**AI Compass — Evidence before hype**

## Tagline

Cut through AI hype in 10 seconds: check any AI app, tool, or model against
documented evidence and visible signals — never an invented black-box score.

## Try it / Repository

- **Repository:** https://github.com/bhuwanb23/ai-compass
- **Demo video (60s):** `<PASTE YOUR YOUTUBE/VIDEO LINK HERE — upload brag.mp4 as Unlisted, then paste URL>`
- **Live demo:** *No hosted URL yet — run it locally in 2 commands (see "How to run" in README): `docker compose up --build`, or backend `uvicorn` + frontend `npm run dev`. All features, including the Rust extension, work with zero API keys; Gemini explanations are optional.*

---

## Project Description (paste into Devpost)

### Problem Statement

AI tools are sold with superlatives ("revolutionary", "10x productivity",
"military-grade") and most "AI checker" websites answer with a single
0–100 trust score produced by a model nobody can audit. Students and
first-time buyers therefore can't tell three very different things apart:

1. a tool with a **documented history** of scams, fake reviews, or
   deceptive billing;
2. a legitimate official product with a real privacy policy; and
3. a brand-new or unknown tool about which **almost nothing is documented**.

Worse, black-box scores hide uncertainty: when evidence is missing, they
guess confidently. People pay, share data, and build projects on that guess.

### Solution Overview

AI Compass is an evidence-first checker. Paste a tool's name (and optionally
its pricing/permission claims) and it answers in **four honest states**
instead of a fake score:

- `documented_risk` — the name matches a documented scam/fake-tool record in
  our curated Trust DB;
- `documented_legitimate` — the name matches an official product identity
  record (identity match, *not* a safety certification);
- `signals_only` — no record matched, but heuristic signals on *your own
  inputs* may deserve a second look;
- `insufficient_evidence` — no record and no strong signals: the honest
  answer is "we don't know yet".

Every layer stays visible and separate: Trust DB identity matches (with
source, date, and scope), descriptive Privacy profiles (which never change
the overall assessment), and three independent Rust heuristic signals —
buzzword density, pricing dark-pattern prompts, and permission-anomaly
review flags — presented as review cues, not findings. Explanations are
generated from the retrieved evidence with Gemini when a key is configured,
and from a deterministic evidence-only fallback otherwise, so the app works
fully with no API key.

### Key Features

- **Verdict check** — enter any AI tool name; see its assessment state, the
  matching evidence record(s), its privacy profile (training-data use,
  retention, third-party processing, user controls) where available, and
  the three separate Rust signals.
- **Side-by-side compare** — compare 2–3 tools' documented Trust/Privacy
  records. Deliberately no combined score: records stay separate so there
  is nothing to game.
- **Home dashboard** — the documented-risk records, documented-legitimate
  identities, and Arena AI leaderboard context. When upstream's current
  leaderboard is unavailable, rows are served as a **date-labelled snapshot
  (2026-10-01)** instead of being passed off as live data.
- **Evidence you can audit** — 33 Trust DB records (8 historical risk
  records: 5 app-store reports plus 3 FTC actions against AI products, and
  25 official identities) and 25 Privacy DB profiles, each with provenance
  (source, date, scope). Startup fails loudly if a database is
  missing or invalid.
- **Guarded matching** — fuzzy name matching requires a score strictly
  above 80 **and** a shared distinctive (non-generic) token, so "AI Photo
  Editor" can't accidentally match an unrelated record.
- **Privacy-aware by design** — privacy profiles are descriptive evidence
  only; they never inflate or deflate the overall assessment.

Try it with: `Genie` (→ `documented_risk`, app-store report) or `DoNotPay`
(→ `documented_risk`, FTC final order — shows the regulator-action records),
`Claude` (→ `documented_legitimate` + privacy profile), or any unknown tool
name (→ `signals_only` / `insufficient_evidence`).

### Technologies Used

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite 8, Tailwind CSS v4, shadcn/ui (Radix), lazy-routed SPA (Home / Verdict / Compare) |
| Backend | Python 3.13, FastAPI, Pydantic v2, httpx |
| Native heuristics | Rust + PyO3 (`compass_core`, built with maturin): `score_buzzword_density`, `detect_pricing_dark_patterns`, `score_permission_anomaly`; API degrades gracefully to "unavailable" if the extension is absent |
| Matching | RapidFuzz with a shared guarded policy (`informative_name_tokens`, strict >80 threshold) used by both evidence loaders |
| Evidence data | Versioned JSON stores with source/date/scope provenance (Trust DB, Privacy DB); JSON schema validation at load |
| Optional LLM | Google `google-genai` SDK (Gemini 2.0 Flash) for evidence-grounded plain/technical explanations; deterministic fallback with no key |
| External data | Arena AI leaderboards v1 API (httpx, 1-hour cache, dated-snapshot fallback with honest labelling) |
| ML (gated) | scikit-learn / sentence-transformers scaffolding behind a data gate — see Honest Limitations |
| Quality & CI | pytest (62 backend tests passing), data validators, GitHub Actions CI (backend tests + Rust `cargo test` + validators + frontend build/lint + Docker image builds), oxlint |
| Packaging | Docker multi-stage builds (maturin → slim runtime), `docker-compose.yml` |

### Target Users

- **Students and beginners** evaluating which AI tool to trust for coursework
  and projects — the exact audience of this challenge;
- **everyday consumers** deciding whether to pay for an AI app or share
  personal data with it;
- **small teams, clubs, and hackathon builders** choosing tools under time
  pressure who need a check they can cite, not a vibe.

### Social Impact

AI hype is an asymmetry problem: sellers know their records, buyers don't.
AI Compass narrows that gap with cited evidence and visible uncertainty —
including saying "insufficient evidence" instead of inventing an answer.
Framing ML honestly (below) is part of that impact: students learn that a
responsible system refuses to train on data it cannot defend.

### Honest Limitations & ML Status (what we deliberately did *not* ship)

- **No trained classifier.** Phase 3 ML is gated scaffolding: the training
  script refuses to train until there are ≥12 complete, real labeled rows
  per class (including a real negative class — currently 20 observations:
  11 positive, 9 unknown, 0 verified negatives). It also refuses to train
  on the synthetic smoke-test fixture. The shipped verdicts therefore come
  from evidence records + transparent heuristics, never from an
  unvalidated model.
- **No invented scores.** There is no 0–100 "trust score" anywhere.
- **LLM is optional and grounded.** Without `GEMINI_API_KEY`, explanations
  use a deterministic evidence-only fallback; the LLM never invents records.
- **Leaderboard honesty.** Arena's current board is broken upstream
  (empty index / 404s verified live), so the app serves the latest working
  dated snapshot and labels it with its date.

---

## Team Details

- **Solo submission** (1 member): design, research, data curation, Rust
  extension, backend, frontend, testing, and documentation.
  `<ADD YOUR NAME / ROLE LINES HERE>`

## How to run (for judges)

```bash
git clone https://github.com/bhuwanb23/ai-compass.git
cd ai-compass
docker compose up --build        # frontend :5173, backend :8000
```

Local dev (Python 3.13, Node):
`backend`: venv → `pip install -r requirements.txt maturin` →
`cd ../rust && maturin develop` → `uvicorn app.main:app --port 8000`;
`frontend`: `npm install && npm run dev -- --host 0.0.0.0` (Vite proxies
`/api` to the backend). Tests: `python -m pytest backend/tests -q` → 62 passed.
No API key required; set `GEMINI_API_KEY` in `backend/.env` only to enable
live Gemini explanations. MIT licensed.

---

## Upload checklist (Devpost "Project Files")

Devpost project files need at least one file showing functionality/design.
Upload in this order:

| # | File (in this repo) | Purpose on Devpost |
|---|---|---|
| 1 | `brag.mp4` → upload to YouTube as **Unlisted**, paste link in "Demo / video" field | 60-second walkthrough with voiceover (primary demo) |
| 2 | `assets/screenshots/home-desktop.png` | Hero screenshot: verdict form + dated Arena snapshot |
| 3 | `assets/screenshots/verdict.png` | Verdict detail: evidence, privacy, signals kept separate |
| 4 | `assets/screenshots/compare.png` | Compare screen |
| 5 | `assets/diagrams/system-architecture.png` | Architecture diagram (Technical Implementation) |
| 6 | `assets/diagrams/ml-pipeline-gate.png` | ML data-gate diagram — honest BLOCKED story |
| 7 | `assets/diagrams/evidence-pipeline.png` | How a verdict is layered |
| 8 | `assets/social-preview.png` | Cover image (1200×630) |

Repository URL field: `https://github.com/bhuwanb23/ai-compass`
(60s video link in the video field; if no live demo URL, the description's
"How to run" covers it — rules list a live demo as "if possible", not mandatory.)

## Criteria map (for quick judge skim — do not paste)

| Criterion (weight) | Evidence in this submission |
|---|---|
| Technical Implementation (30%) | FastAPI + React + Rust/PyO3 extension; guarded fuzzy matching; provenance-validated JSON evidence DBs; Arena API client with cache + dated fallback; 62 pytest tests; CI green (tests, cargo test, build, Docker); `system-architecture.png`, `ml-pipeline-gate.png` |
| Creativity & Innovation (20%) | Four honest assessment states instead of a score; privacy profiles that can never change the verdict; ML *refusal* gate as a designed feature; dated-snapshot labelling instead of fake "live" data |
| Real-World Impact (20%) | Directly targets AI-tool scams/hype; citations (Genie/fake-review cases via ACCC/court records in Trust DB); free MIT tool for students |
| Design & UX (15%) | Branded compass identity, favicon/OG set, responsive Home/Verdict/Compare, skeletons + empty/error states, ≤0.4s typical API responses; screenshots 2–4 above |
| Presentation & Documentation (15%) | This pack covers Problem/Solution/Features/Tech/Users verbatim; README with diagrams, badges, quickstart; `docs/CURRENT_STATUS.md` verified status; 60s narrated demo video |
