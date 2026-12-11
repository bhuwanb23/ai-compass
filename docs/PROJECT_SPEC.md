# AI Compass — Product & Technical Specification

**Spec version:** v2  
**Updated:** 2026-12-01  
**Status:** Product concept and v2 scope documented; Phase 0 scaffold now exists in this repository.

**Scope reconciliation (updated):** Per [`MASTER_BUILD_PLAN.md`](MASTER_BUILD_PLAN.md), the comparison endpoint/view, trending feed, and plain/technical explanation toggle are **implemented** (Phase 4/5 evidence-first contracts; see `docs/CURRENT_STATUS.md`). The full weekly Signal-vs-Noise digest, browser extension, screenshot input, and multilingual output remain roadmap items unless the plan changes. The classifier and wrapper detector remain unimplemented (Phase 3 closed without training; gate-checked scaffolding only).

## 1. Product definition

### Problem statement

Everyday users—especially students, parents, and first-time AI adopters—face a fast-changing market of AI apps and models without a trustworthy, jargon-free way to judge whether a product is legitimate, worth paying for, privacy-conscious, or mostly marketing. An app may be an expensive wrapper around a free tool, use confusing subscription practices, request unnecessary access, or make claims that are not supported by available performance evidence.

### Product goal

Give a user a useful first-pass assessment in one interaction. Combine evidence from more than one source and explain what is known, what is concerning, and what remains uncertain.

### Value proposition

**Name the AI product. See the evidence. Understand the risk. Find a safer option.**

### Target users

- College students comparing AI tools or trying to avoid unnecessary subscriptions.
- Parents and other non-technical users who want an understandable safety check.
- First-time AI adopters who encounter an unfamiliar AI app or model in an ad, app store, or news story.

### Non-goals and boundaries

- Not an API router, model-hosting service, or developer leaderboard.
- Not a guarantee that an app is safe, legitimate, private, or effective.
- Not a legal determination that a company or app is a scam.
- Not a complete app-store crawler or forensic audit in the MVP.
- A leaderboard rank is performance context, not a trust or privacy certificate.
- A lack of records or benchmark data means “not enough information,” not automatically “scam.”

## 2. User flow and main output

### Input

One text field: **“What AI tool did you hear about?”** It can contain an app, model, tool, or a comparison request. Both the single-product verdict (`POST /api/verdict`) and the multi-tool comparison (`POST /api/compare`, 2–3 names) are implemented.

### Verdict card

The intended result includes:

1. **Trust verdict:** 🟢 Legit / 🟡 Caution / 🔴 Avoid, with a short, plain-language reason.
2. **Risk score:** 0–100, if the classifier has adequate inputs. The score is a model estimate, not a proven probability until calibrated.
3. **Evidence and red flags:** the few strongest supported signals, such as subscription terms, permissions, listing language, or known reports.
4. **Try this instead:** a legitimate/free alternative when a supported match exists.
5. **Privacy card:** relevant data-use, retention, sharing, permission, and free-versus-paid information when available.
6. **Benchmark/hype panel:** model ranking or score movement only when the query is a model and the data is available.
7. **Uncertainty/provenance:** where the information came from and when it was checked should be visible or accessible.

### Illustrative mock result (not a verified app assessment)

The supplied brief uses “ChatGenie Pro” as a mock example: **AVOID**, a risk score of 87/100, a claimed $69.99/year price, camera/contact permissions, ChatGPT as an alternative, a privacy note, and a benchmark rank. These values are sample UI copy only and must not be presented as real findings without evidence.

## 3. Feature architecture

### Layer 1 — Trust Engine

#### 3.1 Fleeceware / dark-pattern risk classifier

**Purpose:** Estimate risk from observable app signals and show the strongest contributors.

**Proposed inputs/features:**
- Price structure, including per-week pricing versus a clearly stated annual price.
- Permission count or permission types, where reliable data is available.
- Review sentiment polarity, if review data is collected and licensed/usable.
- Listing language: vague “AI-powered” claims versus specific feature descriptions.
- Trial-to-paid conversion terms, if known.
- Potentially other documented subscription signals from the curated dataset.

**Proposed data and model:**
- A hand-labeled prototype set of approximately 50–80 app records.
- Suggested mix in the brief: 25–30 known fleeceware examples, 25–30 verified legitimate examples, and 10–15 borderline/caution examples. The ranges and total should be reconciled when the dataset is created.
- Logistic regression or a small random forest.
- Output: risk score and up to three contributing features. A separate rule layer may create explicit alerts.

**Important scope distinction:** DARKFLEECE, as described in the supplied notes, examines app UI for dark patterns. The proposed hackathon classifier uses listing/metadata-style signals and is **inspired by** that research; it does not reproduce DARKFLEECE. Its published performance must not be attributed to AI Compass.

**Availability warning:** Some proposed signals—trial conversion, cancellation flow, tiny-print placement, and in-app permission prompts—may not be available from a name-only query or a store listing. For the MVP, use only signals backed by a source or manually curated record; otherwise show “unknown.”

#### 3.2 Hype-vs-substance detector

**Purpose:** Compare public launch language with observable benchmark evidence for a model.

**Proposed flow:**
1. Retrieve current and historical leaderboard data if the model is present.
2. Compare the available score/rank with a prior point (30, 60, or 90 days when available).
3. Analyze the launch announcement’s claims or claim intensity.
4. Present a cautious summary: evidence of measurable movement, limited/marginal evidence, or no usable benchmark data.

**Proposed source:** The supplied brief names the Arena leaderboard data/API at `http://api.wulong.dev` and an `oolong-tea/arena-ai-leaderboards` repository. Endpoint, schema, history coverage, model-name matching, and terms need validation before implementation.

**Interpretation rule:** Rank movement and model-score movement are not interchangeable. Rankings can be noisy or gameable; compare the actual metric and uncertainty where possible. Marketing language versus benchmark deltas is an indicator, not an objective universal “hype score.”

#### 3.3 Privacy risk scanner

**Purpose:** Surface known policy differences in a readable card.

**Proposed JSON profile fields:**
- `trains_on_your_data`: yes / no / conditional / unknown.
- `data_retention_period`.
- `permissions_requested`.
- `third_party_sharing`.
- `free_tier_vs_paid_privacy_difference`.
- Recommended additions: source URL, policy date/version, last checked date, region/tier, and evidence note.

**Initial scope:** Curated profiles for roughly 20–30 AI tools, if time and reliable sourcing allow. The supplied notes mention GitHub Copilot and Google AI Studio as examples of differing privacy practices; current policy details must be checked before being displayed as facts.

### Layer 2 — Intelligence

#### 3.4 Wrapper detector

**Purpose:** Flag when an app appears to offer substantially the same functionality as a known free/legitimate tool at a higher price.

**Proposed signals:**
- Semantic similarity between the app description and known tools.
- Pricing comparison where comparable prices are available.
- Vague listing language or failure to identify a distinctive model/product capability.
- Known curated mappings between apps and alternatives.

**Output language:** Use qualified wording—e.g., “This appears similar to…”—and show the matching evidence. Similarity alone does not prove that an app is a wrapper or a scam.

#### 3.5 “Before You Pay” subscription alerts

**Proposed rule-based signals:**
- Per-week pricing whose annualized cost is easy to overlook. Example from the brief: $4.99/week is about $259.48 over 52 weeks (roughly $260/year).
- A free trial that converts to a paid plan, if terms are known.
- Unclear or difficult cancellation information, if verified.
- Permissions unrelated to the app’s stated function, if verified.
- Confusing subscription increments or poorly disclosed cost, if documented.

Show each specific signal and how it affects the user; do not assert a pattern that has not been observed.

#### 3.6 Trending feed and weekly Signal vs. Noise digest

The latest Master Build Plan schedules a basic trending feed and `GET /api/trending` (Phases 4.5 and 5.4). A proactive weekly digest comparing major announcements with model additions or benchmark changes remains underspecified. The supplied examples—such as a model moving from #4 to #2 on coding benchmarks, a company announcement with no benchmark data, or new apps claiming to use a popular model—are illustrative copy, not verified events.

### Layer 3 — User Experience

#### 3.7 Single-input, visual verdict — MVP

One uncluttered screen, one query field, and a compact result card with a clear traffic-light verdict. Keep the explanation to a few short sentences and prioritize evidence over a wall of generated text.

#### 3.8 Comparison mode — implemented

“ChatGPT vs Claude vs Gemini” side-by-side comparison is implemented as a name-only Trust DB + Privacy DB lookup (`POST /api/compare`, 2–3 distinct names) with a comparison screen. It deliberately computes no classifier score, Rust signal, or combined ranking; benchmark/free-access/best-fit fields from the original brief remain unimplemented. Sample values in the supplied brief are illustrative and require current verification.

#### 3.9 Technical ↔ Plain Language toggle — implemented

Plain and technical explanations are implemented in the backend (`explanation.plain` / `explanation.technical`, each independently LLM-generated or deterministically fallen back) with a toggle on the verdict screen (Phases 4.6 and 5.5). Generated explanations must remain grounded in retrieved evidence.

#### 3.10 Additional future work

- Browser extension.
- Screenshot/ad input and vision-based analysis.
- Multilingual output, including Hindi and Tamil.

## 4. Complete feature register

| # | Feature | v2 status in supplied plan | Notes |
|---|---|---|---|
| 1 | Fleeceware/dark-pattern risk classifier | MVP | Listing/metadata-based prototype; not DARKFLEECE replication. |
| 2 | Risk score and top contributing features | MVP | Requires an evaluated/calibrated model and evidence. |
| 3 | Hype-vs-substance detector | MVP | Depends on validated current/historical benchmark data. |
| 4 | Privacy risk scanner | MVP | Curated JSON; policies need dated sources. |
| 5 | Wrapper detector | MVP | Similarity and pricing signals; qualified wording. |
| 6 | “Before You Pay” alerts | MVP | Rule-based, only for observed/documented signals. |
| 7 | Basic trending feed / endpoint | Implemented (degrades gracefully) | `GET /api/trending` (Phases 4.5 and 5.4); Arena rows when available, documented risks otherwise. A full weekly digest is not yet specified. |
| 8 | Trust verdict card | MVP | Main user-facing synthesis. |
| 9 | Safer-alternative recommender | MVP | Curated mapping and/or semantic matching. |
| 10 | X-vs-Y comparison mode | Implemented | `POST /api/compare` + screen (Phases 4.4 and 5.6); Trust DB + Privacy DB name lookup only, no combined score. |
| 11 | Technical ↔ Plain Language toggle | Implemented | Backend plain/technical explanations + verdict UI toggle (Phases 4.6 and 5.5), with per-mode fallback. |
| 12 | Screenshot/ad input | Future | Vision model proposed in brief. |
| 13 | Multilingual output | Future | Hindi, Tamil, and other languages proposed. |
| 14 | Browser extension | Future | Distribution idea only. |

## 5. Technical architecture and data flow

### Latest stack proposal

The newest supplied architecture proposes a React 19 + Vite + Tailwind/shadcn frontend, a FastAPI/Python backend, scikit-learn and sentence-transformers components, an optional LLM explanation layer, and an optional Rust/PyO3 text-scoring module. It also proposes Vercel for the frontend and Railway or Render for the backend. These are design proposals, not confirmed implementation choices; see [`ARCHITECTURE.md`](ARCHITECTURE.md) for routes, package lists, data structures, deployment notes, and unresolved decisions.

The earlier v1 plan suggested Streamlit/Gradio as the fastest prototype stack. That remains historical context; the newer full-stack architecture supersedes it as the latest proposal, but the team has not confirmed a final stack.

### Suggested MVP data flow

`User query → identify app/model → retrieve supported records → compute independent signals → aggregate a cautious verdict → explain only from retrieved evidence → display sources, dates, and unknowns.`

Possible signal sources:
- Curated trust/fleeceware database (RAG-style retrieval).
- App listing or manually entered features.
- Classifier probability and feature contributions.
- Rule-based subscription/permission flags.
- Curated privacy profiles.
- Benchmark history for model queries.
- Curated alternative mappings or semantic similarity.

The LLM, if used, should be an explanation layer grounded in these inputs—not the only decision-maker. Do not allow it to invent a privacy policy, price, permission, ranking, or source. Comparison, the basic trending feed, and the technical/plain-language toggle are implemented as evidence-only features; the full weekly digest remains underspecified.

## 6. Proposed record shapes (not final schemas)

### Trust record

`name`, `aliases`, `category`, `listing_text`, `price_terms`, `permission_evidence`, `review_signal`, `known_risk_signals`, `label`, `alternative`, `source_url`, `checked_at`, `notes`.

### Privacy profile

Use the fields in section 3.3, plus source URL, policy date/version, region, tier, last-checked date, and confidence/notes.

### Benchmark record

`model_name`, `benchmark_name`, `score_or_rank`, `observed_at`, `source_url`, `methodology_note`, and any uncertainty/coverage fields available from the source.

## 7. Product and safety principles

- Evidence first; explanations second.
- Every time-sensitive fact should have a source and checked date.
- Separate observed facts, classifier estimates, and generated explanation.
- Show “unknown” or “insufficient evidence” where appropriate.
- Make claims proportional to the evidence; avoid calling an app a scam based only on similarity or price.
- Do not conflate benchmark quality with privacy, security, or legitimacy.
- Keep the beginner explanation short and non-judgmental.
