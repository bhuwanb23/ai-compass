# AI Compass — Build & Decision Tracker

**Updated:** 2026-12-01  
**Current product scope:** v2 MVP, as described in the supplied notes.  
**Latest stack proposal:** React + Vite frontend, FastAPI/Python backend, optional Rust/PyO3 module. The earlier Streamlit/Gradio suggestion is retained as history; no final stack choice was confirmed.  
**Implementation status:** No code, test results, or deployment status were reported in the conversation. Items below are therefore tracked as planned/unconfirmed, not as completed work.

## 1. Current status snapshot

| Area | Status | Notes |
|---|---|---|
| Problem and target user | Defined in supplied brief | Students, parents, and first-time AI adopters. |
| Product concept | Defined | Consumer-facing AI trust, privacy, subscription, and benchmark context. |
| v1 feature set | Superseded by v2, retained as history | See Project Spec. |
| v2 feature scope | Proposed | Six core capabilities plus safer-alternative output. |
| Full-stack architecture | Proposed, not selected | Latest notes propose React/Vite + FastAPI/Python + optional Rust/PyO3; see `docs/ARCHITECTURE.md`. |
| Research source verification | Not confirmed | Claims and citations need a source register. |
| Dataset / classifier | Not confirmed | No dataset or evaluation result supplied. |
| Arena API integration | Not confirmed | API schema/history coverage need testing. |
| Privacy profiles | Not confirmed | No JSON records or source dates supplied. |
| UI / app / deployment | Not confirmed | No implementation or live demo reported. |
| Test set / demo recording / submission | Not confirmed | Planned in the original deadline schedule only. |

## 2. MVP work checklist

A checkbox means “not yet recorded as complete in this tracker,” not that work definitely has not happened elsewhere. Update the status and add links/evidence as the project progresses.

### A. Evidence and data foundation

- [ ] Create a source register for fleeceware, privacy, competitor, and benchmark claims.
- [ ] Build a small trust dataset with app name, aliases, category, evidence, label, alternative, source, and checked date.
- [ ] Decide which listing signals can actually be obtained (price, permissions, reviews, description, trial terms).
- [ ] Separate signals that require in-app inspection from signals available in public listings.
- [ ] Create privacy profiles with policy URL/date, tier, region, retention, training use, third-party sharing, and confidence/notes.
- [ ] Confirm the Arena API endpoint, response format, historical coverage, refresh cadence, and usage terms.
- [ ] Confirm whether benchmark records contain a score, rank, or both; preserve the metric and observation date.

### B. Trust classifier

- [ ] Decide whether the target is binary (legit/risk) or multi-class (legit/caution/avoid); document label rules.
- [ ] Assemble and label the proposed 50–80 records, recording sources and label rationale.
- [ ] Reconcile the proposed sample counts (25–30 fleeceware, 25–30 legitimate, 10–15 borderline) with the total and target labels.
- [ ] Split data before feature selection/model tuning; avoid duplicate apps or near-duplicates across train/test.
- [ ] Train a baseline logistic regression; compare with a small random forest only if the dataset supports it.
- [ ] Record confusion matrix, precision, recall, F1, test-set size, class balance, and limitations—not accuracy alone.
- [ ] Show top contributing features and explain how they were computed.
- [ ] Calibrate risk probabilities or call the output a score rather than a probability until calibrated.
- [ ] Set and document verdict thresholds; include an “insufficient evidence”/abstain path.

### C. Other evidence signals

- [ ] Implement “Before You Pay” rules for only verified subscription/permission signals.
- [ ] Annualize weekly pricing transparently (e.g., $4.99 × 52 ≈ $259.48/year).
- [ ] Implement wrapper similarity against a small curated list; show the match and reason, not only a label.
- [ ] Implement safer-alternative mapping for supported records.
- [ ] Fetch benchmark history for 30/60/90 days where available and handle missing/renamed models.
- [ ] Keep rank movement separate from score movement and show the benchmark/source/date.
- [ ] Build a cautious summary for benchmark claims; do not make “hype” a certainty without evidence.
- [ ] Ensure privacy text distinguishes free/paid tiers and does not generalize across plans or regions.

### D. UX and app

- [ ] Build a single input screen with a clear action and one responsive verdict card.
- [ ] Display verdict, brief reason, supported risk signals, alternative, privacy, and benchmark context only when relevant.
- [ ] Make unknown, stale, or conflicting evidence visible.
- [ ] Keep generated explanations grounded in retrieved records and evidence.
- [ ] Do not label an app “scam” based only on an embedding match, low benchmark rank, or missing record.
- [ ] Review on a narrow/mobile viewport and verify the card is readable without scrolling through a wall of text.

### E. Validation, documentation, and release

- [ ] Build a 10–15-query test set with labels and expected evidence; mix high-risk apps, legitimate tools, wrappers, new models, and unknowns.
- [ ] Report test-set results and sample size; do not imply production-grade generalization from a tiny prototype set.
- [ ] Run smoke tests for unknown query, no API data, API failure, missing privacy record, and conflicting evidence.
- [ ] Prepare the three-case demo: high-risk subscription app → legitimate tool → model/benchmark case with nuance.
- [ ] Write Devpost copy that separates completed MVP from planned features.
- [ ] Add sources, limitations, data date, and model evaluation to README/submission.
- [ ] Choose and deploy the frontend/backend. Latest proposal: Vercel + Railway or Render; earlier v1 proposal: Streamlit Community Cloud or Hugging Face Spaces. Verify current plan limits and build support before choosing.
- [ ] Record a two-minute demo video (the brief suggests Loom or OBS).
- [ ] Confirm deployment and demo URL before submission.

### F. Full-stack architecture proposal checklist

- [ ] Decide whether the latest React + FastAPI architecture replaces the original Streamlit/Gradio prototype plan.
- [ ] Decide whether comparison, trending, and Technical ↔ Plain Language are promoted from future work or stay out of the MVP.
- [ ] Lock compatible dependency versions and commit frontend/backend/Rust lockfiles.
- [ ] Define Pydantic request/response contracts, including evidence provenance, timestamps, confidence, and an unknown/insufficient-evidence state.
- [ ] Configure development and production CORS/proxy behavior; keep all LLM/API credentials server-side.
- [ ] Add upstream timeouts, error handling, caching, and a fallback path for Arena/LLM outages.
- [ ] Load models once at FastAPI startup and keep CPU-bound predictions off the async event loop.
- [ ] Decide whether Rust/PyO3 is required; if retained, compile and benchmark it against Python before citing any speedup.
- [ ] Verify the hosting plans can build/run the selected Python, model, and Rust dependencies; recheck all “free tier” claims.

## 3. Original timebox from the supplied plan

The initial v1 plan proposed a roughly 12-hour sprint, before the newer React/FastAPI/Python/Rust architecture was supplied. This schedule is historical; the expanded stack and v2 scope require a fresh estimate and should not be assumed achievable as written.

| Time block | Original activity | Intended output |
|---|---|---|
| Hours 1–2 | Data foundation | Curated `trust_db.json`; basic Arena API fetch and history comparison. |
| Hours 3–5 | Core logic | Retrieval/fuzzy matching, evidence gathering, verdict synthesis, alternatives, hype signal. |
| Hours 6–8 | Frontend and UX | One Streamlit/Gradio input screen and a styled verdict card. |
| Hours 9–10 | Test set and documentation | 10–15 queries, results, Devpost description. |
| Hours 11–12 | Deploy and submit | Public demo, two-minute screen recording, submission. |

The v2 plan adds a classifier, privacy profiles, wrapper checks, and subscription alerts. Prioritize a smaller working flow over claiming unsupported breadth if the deadline is tight.

## 4. Demo acceptance criteria

A demo is ready when:

- A supported high-risk example produces a verdict tied to visible evidence and a verified price/alternative.
- A legitimate mainstream product is not incorrectly flagged simply because it is popular, has a free tier, or has no curated record.
- A model query shows the benchmark name, metric, date, and historical comparison—or clearly says data is unavailable.
- A privacy statement cites the appropriate plan/policy and checked date.
- An unknown query returns uncertainty rather than fabricated facts.
- The app still gives a graceful result if the live benchmark API or LLM service fails.
- Every screenshot/demo claim is labeled as a live result, test result, mock example, or future feature as appropriate.

## 5. Risks and mitigations

| Risk | Why it matters | Mitigation to track |
|---|---|---|
| Tiny or biased labeled dataset | A high score may be unstable or misleading. | Keep a held-out test set, report counts and multiple metrics, call it a prototype. |
| DARKFLEECE metric confusion | The paper’s UI-analysis results are not this project’s metadata classifier results. | Describe it as inspiration; cite the paper separately; report AI Compass evaluation independently. |
| Inaccessible signals | A name-only query may not reveal trial/cancellation flows or actual permissions. | Use curated evidence, record provenance, and say “unknown” when unavailable. |
| Stale privacy information | Policies and tier settings change. | Store source, tier, region, and last-checked date; refresh before demo. |
| Leaderboard instability/gameability | Rank is not ground truth and may change with votes or methodology. | Show benchmark/method/date and treat it as one performance signal. |
| Unsupported scam accusation | Could harm users and the project’s credibility. | Use evidence-based, qualified wording and an abstain/caution state. |
| Scope creep | Six MVP features plus future ideas may exceed the available time. | Ship one credible end-to-end journey; label roadmap items clearly. |
| Live demo dependency failure | External APIs/LLMs can fail during judging. | Cache sample data and prepare a clearly labeled fallback/demo mode. |

## 6. Decisions to record

These are unresolved in the supplied materials; record a decision and date when chosen.

- [ ] **Input coverage:** Which exact app/model names and languages are supported in the demo?
- [ ] **Classifier labels:** Binary risk score, three-class verdict, or both? What are the label definitions?
- [ ] **Evidence threshold:** What minimum evidence is required for Legit/Caution/Avoid, and when does the app abstain?
- [ ] **Data acquisition:** How will listing price, permissions, reviews, and subscription details be collected lawfully and consistently?
- [ ] **Benchmark source:** What endpoint/fields/history window are actually available and stable?
- [ ] **Privacy scope:** Which 20–30 tools can be researched with reliable, current sources? Which region and plan?
- [ ] **LLM provider:** OpenAI or Gemini, or no external LLM for the first demo?
- [ ] **Stack/hosting:** Confirm React + Vite + FastAPI vs the earlier Streamlit/Gradio option; confirm Vercel + Railway/Render vs Streamlit Cloud/Hugging Face Spaces. Verify current costs, quotas, build support, and Rust compatibility.
- [ ] **Rust/PyO3:** Keep the Rust module, or defer it unless a benchmark proves value? Who owns the build/integration?
- [ ] **MVP cut line:** Which feature is dropped first if time/data is insufficient?
- [ ] **Submission timing:** The original notes state a deadline of **Dec 1, 2026 at 11:45 pm PST**; confirm the applicable event deadline and timezone.

## 7. Change log

| Date | Change |
|---|---|
| 2026-12-01 | Consolidated the supplied v1 Define → Ideate → Prototype plan, competitor/judging benchmark, and AI Compass v2 feature blueprint into a master spec and tracker. |
