# AI Compass — Phase 1 Data Specification

**Version:** 1.0, project-authored

**Checked:** 2026-12-01

**Status:** Data contract and smoke-test fixture; not a trained model or a product safety certification.

## Source of truth and scope

The CSV columns, taxonomy IDs, field names, and group profiles below are AI Compass design decisions. External research grounds the concepts and examples; it does **not** define this schema or supply these IDs. The spec formalizes the Phase 1 design in the repository so future edits are reviewable.

**Implementation fidelity note:** the exact earlier Phase 1 tables were not present in the checked-in files or retained context available during this pass. This is therefore a project-authored, reviewable v1 reconstruction from the described ten-feature design and the evidence rules—not a claim that every label/column name is a verbatim transcription of earlier chat text. If an earlier exact table is later available, reconcile it here before treating this version as locked.

## Schema reconciliation addendum (2026-12-01)

The 24-column file described below is the **synthetic smoke-test fixture**, not the real model-training matrix. The canonical real-model input is a separate 16-column CSV with 14 locked features plus `app_name` and `label`; its feature list, missing-value rules, provenance sidecar, and current partial-seed status are specified in [`PHASE1_TRAINING_DATA.md`](PHASE1_TRAINING_DATA.md). Keep `ai_compass_smoke_test.csv` synthetic and out of training/evaluation. The current real-observation sidecar has 20 records: eleven historically scoped positive labels from three source groups (five Sophos examples, five app-level observations from one AI-companion study, and one Australian JustAnswer web-intake outcome), eight current App Store snapshots with `unknown` labels, and one separate U.S. JustAnswer complaint record that remains `unknown`; it has no negative controls. The user-approved scope now includes chatbot-driven web purchase/intake funnels for non-AI services, with each jurisdiction kept separate. The complete-case training CSV currently has zero rows and training is blocked. Current official U.S. App Store and pricing evidence is captured for Claude, ChatGPT, Gemini, Copilot, and Perplexity, but no current binary labels were assigned. Cross-domain, adjacent, and privacy/security leads remain separate in `backend/train/data/phase1_risk_leads.json`.

Important distinctions:

- A reported historical fleeceware example is not a finding about a current app with a similar name.
- `known_legit` means an official product identity/source was confirmed. It does not mean the product is safe, private, or free of dark patterns.
- `ai_compass_smoke_test.csv` is the **synthetic smoke-test fixture**. None of its app names or feature values describe real apps. Do not use it to claim model accuracy or generalization. The separate `ai_compass_training_seed.csv` is sidecar-derived and complete-case-only; it currently has only the 16-column header because no real row has a complete feature vector and binary label.
- Privacy findings are scoped to the product surface, plan, feature, and controls named in each record. Unknown or unverified details remain unknown.
- No aggregate privacy grade is calculated.

## 1.1 Dark-pattern taxonomy

Labels are multi-label signals for documented interface behavior, not legal conclusions. A label may be assigned only when a dated source or direct observation supports the behavior. The taxonomy is inspired by subscription-UI concepts discussed by DARKFLEECE and by the bounded historical examples in Sophos X-Ops; names and IDs are AI Compass's own.

| ID | Label | Definition | Minimum evidence before assigning |
|---|---|---|---|
| DP01 | `hidden_information` | Material subscription, trial, renewal, or price terms are present but materially obscured or difficult to notice. | Dated screen/listing copy showing the relevant terms and their presentation. Missing information alone is not proof of concealment. |
| DP02 | `forced_continuity` | A free/discounted trial or initial offer rolls into recurring billing, with the transition or recurring charge not made salient enough for an informed choice. | Dated trial and renewal terms or direct UI observation. A trial that clearly discloses renewal is not sufficient by itself. |
| DP03 | `drip_or_obscured_pricing` | A displayed price or fee structure makes the likely total cost difficult to understand (for example, a recurring weekly price shown without a clear equivalent billing period). | Dated price presentation and the applicable billing interval. Do not treat weekly billing alone as misconduct. |
| DP04 | `cancellation_obstruction` | Cancellation is hidden, confusing, or needlessly difficult relative to signup. | Dated cancellation flow or authoritative report describing the observed steps. Do not infer from a generic cancellation policy. |
| DP05 | `false_urgency` | A countdown, scarcity, or limited-time claim creates urgency that is false or unsupported. | Evidence that the specific urgency claim is fabricated, reset, or otherwise misleading; urgency wording alone is not enough. |
| DP06 | `interface_interference` | Layout, control styling, or interaction design steers users toward an unwanted choice or makes decline/close actions materially harder. | Screenshot/video or reliable dated report of the actual interface. |
| DP07 | `nagging` | Repeated prompts interrupt normal use to push subscription, permissions, reviews, or another action. | Direct observation or a dated report documenting repetition and context. |
| DP08 | `coerced_action` | A user is pressured or required to take an unrelated action—such as rating/reviewing or subscribing—to access ordinary functionality. | Direct observation or dated evidence that the action gates/interrupts access. |
| DP09 | `privacy_choice_manipulation` | Consent, tracking, or privacy controls are presented in a way that materially nudges users toward broader data use or makes refusal difficult. | The relevant consent UI/settings and the choice architecture. A permission request alone is not a dark-pattern finding. |
| DP10 | `deceptive_social_proof` | Reviews, ratings, testimonials, or popularity indicators are fabricated, manipulated, or presented deceptively. | Source evidence of fabrication/manipulation; a high rating or suspicious-looking review pattern alone is not proof. |

### Taxonomy use rules

- Multiple IDs may apply to one record; store them as a list.
- A product or listing can have no evidenced pattern, one or several evidenced patterns, or an **unknown** status.
- Do not infer a pattern from a price point, app name, model wrapper similarity, missing documentation, or an isolated rating.
- Dark-pattern evidence describes a behavior; it does not by itself establish criminal fraud, malware, or a current store status.

## 1.2 Privacy database fields

Each object in `backend/app/data/privacy_db.json` uses these fields:

| Field | Meaning |
|---|---|
| `product_id` | Stable AI Compass identifier. |
| `product_name`, `vendor`, `aliases` | Product identity; aliases require a source-backed identity match. |
| `product_surface` | Exact app, feature, or service surface covered by the source. |
| `plan_scope` | Plans/accounts to which the evidence applies. |
| `region_scope` | Region if stated; otherwise `unknown` or `not specified`. |
| `training_use.status` | One of `no`, `no_by_default`, `yes`, `yes_by_default`, `conditional`, or `unknown`. |
| `training_use.summary` | Plain-language evidence, including exceptions and settings. |
| `retention.status`, `retention.summary` | Retention behavior for the named data/surface, or an explicit unknown. |
| `third_party_processing.status`, `third_party_processing.summary` | Whether prompts/content are sent to providers or other processors; distinguish processing from training. |
| `data_types` | Input/content types covered by the cited source. |
| `controls` | User/admin controls explicitly documented by the source. |
| `source_url`, `source_title`, `policy_updated_at` | Provenance; `policy_updated_at` is null when not established. |
| `checked_at` | Date the source was checked (2026-12-01 for this batch). |
| `confidence` | Evidence strength (`high`, `medium`, `low`) for the narrow statement recorded—not a privacy grade. |
| `notes` | Scope limits, missing details, policy exceptions, or identity caveats. |

`unknown` is a valid value. Retention, location, deletion, and training are separate facts and must not be inferred from each other. Consumer, enterprise, API, and feature-specific claims must not be merged into one generic vendor claim.

## 1.3 Classifier CSV schema — exactly 24 columns

File: `backend/train/data/ai_compass_smoke_test.csv`.

| # | Column | Type / rule |
|---:|---|---|
| 1 | `record_id` | Stable record key; synthetic fixture IDs begin `SYN-`. |
| 2 | `profile_group` | One of `A`–`H`; defined below. |
| 3 | `app_name` | Synthetic placeholder name in this fixture; a future real row uses the observed listing name. |
| 4 | `platform` | Platform/surface (`Android`, `iOS`, `Web`, or `Synthetic`); unknown values are blank. |
| 5 | `category` | Broad app category, such as chat, writing, image, or unknown. |
| 6 | `origin_type` | `synthetic`, `observed_listing`, or `historical_report`; this fixture uses only `synthetic`. |
| 7 | `source_url` | Primary listing/report URL for real observations; synthetic URI for fixture rows. |
| 8 | `source_checked_at` | ISO date of observation; fixture generation date for synthetic rows. |
| 9 | `listing_text` | Listing text/description used for feature extraction; synthetic text in this fixture. |
| 10 | `price_text` | Raw price/trial language; blank if unavailable. |
| 11 | `price_per_week_usd` | Numeric USD/week; blank if not evidenced or currency conversion is unsupported. |
| 12 | `permission_list` | Semicolon-separated observed permissions; blank if unknown. |
| 13 | `permission_count` | Count of evidenced permissions; blank if unknown. |
| 14 | `review_sentiment` | Normalized synthetic/observed sentiment in `[-1, 1]`; blank if not computed from a defined review sample. |
| 15 | `review_count` | Count of reviews in the cited sample/source; blank if unknown. |
| 16 | `buzzword_density` | `HYPE_WORDS` matches divided by description token count; range `[0, 1]`; blank if not computed. |
| 17 | `free_trial_flag` | `true`, `false`, or blank/unknown. |
| 18 | `auto_convert_flag` | `true`, `false`, or blank/unknown; `true` requires renewal terms. |
| 19 | `pricing_pattern_count` | Count of explicitly observed pricing-pattern signals under the documented extractor; blank if unknown. |
| 20 | `description_length` | Character count of `listing_text`. |
| 21 | `developer_other_apps_count` | Other apps attributed to the developer at capture time; blank if unknown. |
| 22 | `days_since_last_update` | Days from the source's last-update date to `source_checked_at`; blank if either date is unavailable. |
| 23 | `label` | `risk`, `non_risk`, or `unknown`; see label rules below. |
| 24 | `label_rationale` | Short rationale plus evidence limitation; synthetic rows say they are synthetic. |

### Ten candidate classifier features

The ten numeric/boolean inputs are columns 11, 13–14, and 16–22: weekly price, permission count, review sentiment, buzzword density, free-trial flag, auto-convert flag, pricing-pattern count, description length, developer's other-app count, and days since last update. The other columns provide identity, raw text, grouping, labels, and provenance. The fixture is for schema/parser smoke tests only; its feature values are not observed app data.

### CSV label rules

- `risk`: a synthetic example contains at least one of the defined subscription/interface warning signals; this is not a legal or fraud finding.
- `non_risk`: a synthetic example has transparent/low-pressure signals; this is not proof that a real product is legitimate or safe.
- `unknown`: evidence is intentionally incomplete or mixed; this is not a negative example.

Do not train or report evaluation results from this synthetic fixture. It is not an independently sampled or labeled app dataset.

### Synthetic group profiles A–H

| Group | Purpose | Expected label | Rows |
|---|---|---|---:|
| A | Weekly-price salience / total-cost example. | `risk` | 4 |
| B | Trial-to-recurring-conversion disclosure example. | `risk` | 4 |
| C | Repeated paywall or unrelated rating prompt. | `risk` | 3 |
| D | Cancellation/decline-path friction example. | `risk` | 3 |
| E | Permission/privacy-choice pressure example. | `risk` | 3 |
| F | Urgency/social-proof/interface-pressure example. | `risk` | 3 |
| G | Clear pricing, optional trial, and low-pressure example. | `non_risk` | 25 |
| H | Missing, conflicting, or too-sparse signals. | `unknown` | 15 |

All 60 fixture rows are synthetic. Group profiles are test cases, not claims about real apps. Future observed rows must carry actual listing/report URLs, dates, and label rationale; unknown fields stay blank.

## Seed data and known limits

- The starter `trust_db.json` was empty. The source-backed seed now records five **historical Sophos-reported examples** from one 2023 article. Sophos used qualified wording such as “fleeceware-like” for some examples; current listing, developer, price, and behavior are not inferred.
- This evidence does not justify padding the historical-risk register to 20 real apps. Additional named entries require their own primary report/listing identity and date.
- The `known_legit` bucket contains 25 official product identities for lookup coverage. It does **not** certify them as safe, private, or free of dark patterns, and it is not a 25-row classifier training class.
- `ChatGenie Pro` is intentionally not aliased to AppNation's Genie. The exact product identity remains unresolved.
- Sophos prices in its May 17, 2023 article are historical observations, not current prices.
- No model was trained and no classifier performance is claimed in Phase 1.

## Source register

- Sophos X-Ops, [“FleeceGPT” mobile apps target AI-curious to rake in cash](https://www.sophos.com/en-us/blog/fleecegpt-mobile-apps-target-ai-curious-to-rake-in-cash), published 2023-05-17; checked 2026-12-01. Supports only the named, bounded historical cases recorded in `trust_db.json` and the 14-feature sidecar.
- Sophos X-Ops [IoC CSV](https://raw.githubusercontent.com/sophoslabs/IoCs/master/fleeceware-chatbot-apps.csv), checked 2026-12-01. Contains two package-hash indicators; it is not a 20-app database and does not prove current status.
- Yue et al., [DARKFLEECE: Probing the Dark Side of Android Subscription Apps](https://www.usenix.org/conference/usenixsecurity24/presentation/yue), USENIX Security 2024. Research inspiration: subscription UI analysis and dark-pattern features. AI Compass does not reproduce its UI-based detector or claim its results.
- Current official-product U.S. App Store listings and pricing pages, checked 2026-12-01: [Claude](https://apps.apple.com/us/app/claude-by-anthropic/id6473753684) / [pricing](https://claude.com/pricing), [ChatGPT](https://apps.apple.com/us/app/chatgpt/id6448311069) / [pricing](https://chatgpt.com/pricing/), [Gemini](https://apps.apple.com/us/app/google-gemini/id6477489729) / [Google AI plans](https://one.google.com/about/google-ai-plans/), [Copilot](https://apps.apple.com/us/app/microsoft-copilot/id541164041) / [individual pricing](https://www.microsoft.com/en-us/copilot/pricing/individuals), and [Perplexity](https://apps.apple.com/us/app/perplexity-ai-agent-search/id1668000334) / [Pro plans](https://www.perplexity.ai/pro). Complete displayed descriptions, key App Store metadata/IAP rows, and relevant price-card excerpts are preserved in `phase1_observations.json`; all five current records remain `unknown`, and none is a checkout audit or safety certification.
- Rauh et al., [“Playing Games with My Heart: An Evaluation of AI Companion Apps”](https://arxiv.org/html/2605.08093v2), arXiv v2 dated 2026-08-07, reports a scripted manual Android UI evaluation with a November 2025 snapshot of Replika, Linky, Paradot, HiWaifu, and Nomi. It documents monetization/paywall/cancellation-related concerns and gives app-level information-flow / choice-architecture annotation totals. The five Phase 1 rows share one label source group; the table totals include non-subscription patterns and are not model features or severity scores. The 2026 Google Play pages are used only to cross-check current product/package identifiers, not to fill 2025 listing or feature data.
- The user-approved scope includes chatbot-driven web purchase/intake funnels for non-AI services as separately scoped web surfaces. The [ACCC’s JustAnswer release](https://www.accc.gov.au/media-release/justanswer-to-pay-10m-in-penalties-for-misleading-pricing-representations-and-misleading-affiliation-claims), dated 2026-07-08, reports a Federal Court outcome and company admission about an Australian AU$2 join-fee representation and AU$45–75 monthly subscription in a website chat-widget flow; this is one historical positive source group, and AI-model use by the widget is not established. The separate [FTC JustAnswer complaint](https://www.ftc.gov/system/files/ftc_gov/pdf/JustAnswerComplaint_FILED.pdf), filed 2026-01-13, describes a U.S. Pearl chatbot flow but remains an allegation and is kept `unknown`; its terms are not merged with the Australian outcome.
- NextGen AI Chat Assistant, [U.S. App Store listing](https://apps.apple.com/us/app/nextgen-ai-chat-assistant/id6738577014), checked 2026-12-01. The listing terms and selected public reviews/developer replies are preserved as a current unknown observation; user allegations are not treated as verified conduct.
- TechCrunch, [“Apple’s Cal AI crackdown signals it’s still policing the App Store”](https://techcrunch.com/2026/04/21/apples-cal-ai-crackdown-signals-its-still-policing-the-app-store/), published 2026-04-21. Kept as an adjacent historical subscription-interface lead; Cal AI is not a chatbot and is excluded from the current chatbot-centered seed.
- 404 Media, [“Massive AI Chat App Leaked Millions of Users Private Conversations”](https://www.404media.co/massive-ai-chat-app-leaked-millions-of-users-private-conversations/), published 2026-01-29, and Malwarebytes, [“AI chat app leak exposes 300 million messages tied to 25 million users”](https://www.malwarebytes.com/blog/news/2026/02/ai-chat-app-leak-exposes-300-million-messages-tied-to-25-million-users), published 2026-02-09. These report a historical Firebase data exposure affecting Chat & Ask AI; Malwarebytes reports remediation. It is tracked separately as a privacy/security lead, not a subscription/dark-pattern label.
- FTC, [Cleo AI settlement release](https://www.ftc.gov/news-events/news/press-releases/2025/03/cash-advance-company-cleo-ai-agrees-pay-17-million-result-ftc-lawsuit-charging-it-deceives-consumers), published 2025-03-27. Kept as an adjacent cash-advance/fintech case, not a chatbot observation.
- Product privacy URLs, checked 2026-12-01, are stored on each record in `backend/app/data/privacy_db.json`. The exact plan, feature, and exceptions are stated in each profile.
