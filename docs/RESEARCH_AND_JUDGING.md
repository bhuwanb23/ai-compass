# AI Compass — Research, Competition & Judging Notes

**Updated:** 2026-12-01  
**Evidence status:** This document records claims supplied in the project brief. The claims below have not been independently verified in preparing this documentation. Add direct source URLs, publication dates, and checked dates before using them as public-facing facts.

## 1. Problem evidence supplied in the brief

| Claim in supplied notes | Source named in notes | How it supports the project | Verification needed |
|---|---|---|---|
| Fleeceware has extracted billions of dollars from mobile consumers by 2026. | General claim in brief | Establishes consumer harm and urgency. | Find a direct, dated source and clarify the scope/time period. |
| Sophos examined five apps described as ChatGPT fleeceware; subscriptions ranged from about $10/month to more than $70/year for near-zero functionality. | Sophos / Sophos X-Ops | Concrete example of expensive AI wrappers/fleeceware. | Confirm article, app names, exact plans, and date. |
| “Genie” generated $1 million over the prior month alone. | Sophos-related claim in brief | Illustrates the commercial scale of a single app. | Confirm what “Genie” refers to, revenue estimate, and reporting period. |
| More than 400 AI scam apps were found on official stores as recently as September 2026. | Source not specified in the brief | Supports the claimed scale of the issue. | Locate original report and clarify “scam app” definition. |
| 84 fleeceware apps were associated with over seven million downloads and roughly $8.5 million/month; tactics included tiny-print pricing, confusing subscriptions, and trial conversion. | Source not specified in the brief | Supports the proposed “Before You Pay” alerts. | Identify original report, date, measurement method, and exact amount. |
| DARKFLEECE reportedly achieved 93.43% detection accuracy on its dataset; it examined 13,597 apps and found different levels of fleeceware in 75.21% of 589 subscription apps, with around five billion downloads. | USENIX Security / DARKFLEECE, as named in the brief | Academic inspiration for analyzing dark patterns in subscription apps. | Verify the paper, metric, denominator, study date, and wording. Do not present these as AI Compass results. |
| Hundreds of rigged votes can skew AI model rankings on Chatbot Arena; rankings reflect subjective preferences and can change quickly. | Independent reporting, not linked in brief | Supports treating leaderboards as one signal rather than a final verdict. | Add reporting link/date and quantify what “hundreds” means. |
| Developer-facing LLM routers are crowded and optimize API cost/routing, not consumer trust. | Brief lists OpenRouter, Entelligence, Cursor Router, Ramp Router, Not Diamond, LiteLLM, RouteLLM. | Differentiates the consumer-facing user and problem. | The brief says “nine” but names seven; reconcile the count and verify competitor descriptions. |
| Current AI privacy practices vary by tool and by free/paid tier. | 2026 privacy research described in brief | Motivates a tier-aware privacy card. | Link sources and verify current product-specific policy language. |
| GitHub Copilot reportedly has options that limit code storage/training and reduce telemetry; Google AI Studio free-tier data use raised concerns. | Examples in brief | Illustrates that policies differ by product and tier. | Check official policies, plan, region, settings, and date before using. |
| A consumer-facing tool combining trust, privacy, fleeceware signals, and plain-language guidance is missing. | Competitive-gap conclusion in brief | Core novelty claim. | Treat as a market-scan hypothesis, not an established universal fact; record search scope. |

### Research-use rule

Research figures are background evidence, not app outputs. For the prototype, store source and date alongside each claim. If a source cannot be confirmed, omit the number or label it clearly as unverified.

## 2. Product/competitor landscape supplied in the brief

The project notes distinguish three kinds of existing tools:

1. **Multi-model chat platforms:** Poe and ChatHub.
2. **Benchmark/comparison resources:** Artificial Analysis and live leaderboards.
3. **Developer-oriented routers:** OpenRouter and similar products, which the brief says require technical setup/API knowledge.

Other named comparisons:
- ChatPlayground is described in the brief as charging $20/month for side-by-side model comparison.
- Voibe’s “AI Privacy Tracker 2026” is described as a static privacy scoreboard aimed at professionals.

All product capabilities, pricing, and “none exist” comparisons should be rechecked before inclusion in a submission. AI Compass’s differentiation claim is specifically the combination of consumer-readable trust signals, privacy, subscription warnings, alternatives, and benchmark context—not simply model comparison.

## 3. Hackathon landscape supplied in the brief

### Participation estimates

- ML Empowerment Build Challenge 4.0: 323 participants, according to the notes.
- Challenge 3.0: 662 registered participants; approximately nine projects submitted, estimated in the notes.
- Challenge 1.0: 599 participants.
- The brief estimates a 1–3% submission rate and roughly 5–15 actual competing projects. This is an estimate, not a confirmed submission count.

### Challenge 1.0 winners named in the notes

- **MediFairNet** — Best Overall Project.
- **EYE HEART CONNECTION** — Most Innovative Project.
- **DocuRec AI — Intelligent Indian Document Processing** — Most Impactful Project.
- **AnemiaLens** — AI for Health.
- **FUSIONPILOT** — AI for Education.
- **Agro-doc** — Sustainability AI.
- **ClinicScribe** — Conversational AI.
- **SecureVista** — Most Scalable Solution.
- **DataLens** — Data-Driven Insights.
- **ML-Labs** — Best Web AI App.

### Challenge 3.0 examples named in the notes

- **Hum:** Sound recognition for people who communicate without words; the project description claims 90% accuracy on unseen data, on-device operation, and that audio does not leave the phone.
- **RxBridge:** Reads a prescription and provides medicine, dose, and timing in the user’s language using a pictogram day-grid, spoken output, and per-field confidence.
- **NadiNet:** Uses satellite radar to warn about riverbank collapse risk during monsoon conditions around the Jamuna.
- **KaizenSQL:** A Go CLI that mentors users on SQL performance through Socratic guidance.

These are examples and descriptions transcribed from the supplied notes; confirm the gallery/source before citing them publicly.

### Patterns inferred in the brief

- Healthcare/medical projects appeared frequently among winners.
- Specific user stories (non-verbal communication, prescription understanding, flood warnings) were presented as stronger than broad “AI for everyone” framing.
- A working demo and credible evaluation figures can help judges understand technical merit.
- India-local context is present in past projects but is not, by itself, a differentiator.
- Developer tools can win, so AI Compass’s consumer focus must be paired with technical evidence.

**Implication for AI Compass:** Keep the story concrete—e.g., a beginner about to pay for an expensive AI wrapper—and show what evidence changed the decision. Do not rely only on broad market claims.

## 4. Judging rubric and estimates from the supplied benchmark

The stated rubric is:

| Criterion | Weight |
|---|---:|
| Technical Implementation | 30% |
| Creativity & Innovation | 20% |
| Real-World Impact | 20% |
| Project Design & User Experience | 15% |
| Presentation & Documentation | 15% |

### Initial estimate from the notes

| Criterion | Weight | Initial estimate | Weighted contribution |
|---|---:|---:|---:|
| Technical Implementation | 30% | 7.5/10 (one earlier passage says 7/10) | 2.25 |
| Creativity & Innovation | 20% | 9/10 | 1.80 |
| Real-World Impact | 20% | 8.5/10 | 1.70 |
| Design & UX | 15% | 7.5/10 | 1.13 |
| Presentation & Documentation | 15% | 8/10 | 1.20 |
| **Total** | **100%** |  | **about 8.08/10** |

### Revised v2 estimate from the notes

| Criterion | Weight | Projected estimate | Why the notes expect improvement |
|---|---:|---:|---|
| Technical Implementation | 30% | 9.5/10 | Classifier, retrieval, benchmark data, and explainability. |
| Creativity & Innovation | 20% | 9.5/10 | Wrapper checks, hype analysis, and consumer-facing signal interpretation. |
| Real-World Impact | 20% | 9/10 | Visible risks and potential money saved. |
| Design & UX | 15% | 9/10 | One input, visual verdict, and future comparison/reading modes. |
| Presentation & Documentation | 15% | 9/10 | Academic context, test plan, and demo narrative. |
| **Total** | **100%** |  | **9.25/10, rounded to about 9.3** |

These are internal projections, not judge scores or guarantees. A trained model and extra features do not automatically earn these marks; evidence quality, execution, and demo reliability matter.

## 5. SWOT from the supplied benchmark

| Strengths | Weaknesses |
|---|---|
| Novel consumer-trust framing within the reported project landscape. | No custom model or evaluation result was confirmed at the time of the notes. |
| Addresses a documented consumer-protection problem and AI-beginner audience. | Broad feature ambition for a short deadline; several inputs may be difficult to collect. |
| Clear one-input-to-verdict interaction. | Preventive impact can be less visually obvious than a capability-creating tool. |
| Connects trust, privacy, price, alternatives, and performance context. | Risk of appearing to be an LLM wrapper if evidence and model evaluation are weak. |

| Opportunities | Threats |
|---|---|
| Distinctive category compared with the projects listed in the brief. | A polished accessibility/health project with a strong custom model could score higher technically. |
| Strong demo story: avert a specific unnecessary expense. | Live API or demo failure; historical data gaps. |
| Transparent evaluation and source provenance can build credibility. | False positives, stale policy data, or unsupported “scam” claims could damage trust. |

## 6. Presentation strategy supplied in the brief

- Demo three distinct cases: a known/high-risk subscription app, a legitimate mainstream tool, and a model/new claim with nuanced or missing benchmark evidence.
- Show a concrete potential cost avoided, but only where price evidence is verified.
- Use one polished screen rather than many unfinished screens.
- Include a small test table and clearly state sample size, label source, and limitations.
- Present comparison mode, weekly digest, multilingual support, screenshot analysis, and browser extension as future work unless they are actually implemented.

## 7. Source and claim register to complete

Before publishing a Devpost page or recording claims, add for each factual assertion:

- Direct source URL and title.
- Publisher/author and publication/update date.
- Date checked.
- Exact wording/number and its denominator or scope.
- Where it appears (UI, README, demo, submission).
- Whether it is external research, a product fact, a project result, or an estimate.

The API URL and research names recorded here came from the user-provided project notes; they are not verification of source availability or content.
