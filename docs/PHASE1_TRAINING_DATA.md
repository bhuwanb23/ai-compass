# AI Compass — Canonical Training Data Contract

**Locked feature contract:** 2026-12-01

**Status:** 14 model features specified; evidence-backed seed is partial and not trainable.

## Canonical model matrix

The earlier 24-column CSV remains the **synthetic parser/smoke-test fixture** only. It is not a training source. For real observations, the model matrix has exactly 14 feature columns plus `app_name` and `label` (16 CSV columns total). The sources, dates, identity notes, plan/surface scope, field-level evidence, and uncertainty are preserved in `backend/train/data/phase1_observations.json`, not discarded.

```csv
app_name,price_per_week_usd,has_free_trial,auto_converts_trial,free_tier_exists,wraps_free_tool,permission_count,unexpected_permission_count,review_sentiment_score,buzzword_density,description_length_chars,developer_other_app_count,days_since_last_update,pricing_dark_pattern_count,claims_beats_competitor,label
```

The order is enforced by `backend/train/feature_extractor.py`.

| # | Feature | Type | Evidence and extraction rule |
|---:|---|---|---|
| 1 | `price_per_week_usd` | float | Explicit weekly USD plan price from the captured listing/offer. Do not convert monthly/annual prices. If a complete, current plan menu was checked and confirms no weekly plan, record `0.0` for confirmed absence; use null if the offer set is incomplete or ambiguous (including multiple weekly variants with no canonical selection). State the source scope in the evidence manifest. |
| 2 | `has_free_trial` | 0/1 | A time-limited trial must be stated in the captured product/price text. “Free to download” or “try for free” alone is not enough. |
| 3 | `auto_converts_trial` | 0/1 | Set only when the trial is explicitly stated to become a paid recurring subscription. Ordinary auto-renewal wording is a review signal, not proof of an undisclosed conversion. |
| 4 | `free_tier_exists` | 0/1 | Ongoing no-cost access independent of a time-limited trial. A store’s “Free” download badge or a few free uses with unclear reset/continuation is insufficient; use blank when uncertain. |
| 5 | `wraps_free_tool` | 0/1 | The project’s wrapper indicator: source evidence that the app wraps/connects to a named third-party AI/API. Record separately whether the source establishes a *free* API/tier; API use alone does not prove that the API itself is free. |
| 6 | `permission_count` | int | Count only a complete, comparable permission list for the platform/surface. Apple privacy data categories are not an OS permission count. Missing evidence stays blank. |
| 7 | `unexpected_permission_count` | int | Count of permissions flagged by the contextual Rust review against the documented category baseline. Do not treat a flag as wrongdoing; do not infer a count from incomplete lists. |
| 8 | `review_sentiment_score` | float | Use a defined, reproducible review sample and scoring method. A star average, a single anecdote, or a selectively quoted review is not a comparable sentiment score. |
| 9 | `buzzword_density` | float | `compass_core.score_buzzword_density()` on the complete captured listing description. The score is lexical, not a probability or verdict. |
| 10 | `description_length_chars` | int | Character count of the same complete description used for the buzzword feature. |
| 11 | `developer_other_app_count` | int | Count from a complete developer portfolio/listing at the capture date. A partial “more by” page is a lower bound, not the total. |
| 12 | `days_since_last_update` | int | Days between an evidenced last-update date and the record's `source_checked_at`. If the date is absent or only relative without a reliable capture time, leave blank. |
| 13 | `pricing_dark_pattern_count` | int | Number of prompts returned by `detect_pricing_dark_patterns()` on a sufficiently complete, captured pricing excerpt. It is **not** the number of proven dark patterns; individual prompts must be reviewed. Incomplete summaries keep the feature blank, while raw prompts remain in the score sidecar. |
| 14 | `claims_beats_competitor` | 0/1 | High-precision lexical check on a complete listing for explicit named comparisons such as “beats GPT-4,” “better than ChatGPT,” or “surpasses Claude.” A superlative without a named competitor is not sufficient. |

### Missing values and provenance

- Unknown values remain null in the observation JSON. The training CSV now contains only binary-labeled rows with all 14 features present; rows with any null and all `unknown`-label rows remain in the sidecar/scores output and are excluded rather than imputed.
- The matrix contains no provenance columns by design. Every training row maps to a stable `record_id` in the sidecar, which carries product/store identity, source URL/title, capture date, observation date, field-level evidence, label rationale, and uncertainty.
- Every binary-labeled observation carries a `label_source_group_id` in the sidecar and score output. Rows from the same report/study are not independent evidence groups and must remain together in any future train/test split, in addition to grouping by app/listing identity. The validator requires this field for binary labels.
- `observed_at` may be an exact ISO date or a `YYYY-MM` value paired with `observed_at_precision: "month"`; do not invent a day when the source gives only a month.
- A feature computed from a partial listing or incomplete pricing excerpt is not written into the model matrix. The Rust output may still be kept as a diagnostic in `phase1_extracted_scores.json`.
- Use `unknown` as the label when identity/version/evidence does not support a binary annotation. Unknown rows are excluded from supervised training.

## Label rules

- `1` means an evidence-backed, bounded risk observation for the *captured version/date*. It is not a legal finding, malware determination, or current-status claim.
- `0` must not be assigned merely because a vendor/product identity is official, a page says “free,” or no adverse report was found. A negative-control label requires comparable evidence for the relevant listing/pricing/onboarding scope and date.
- If evidence is dated, app identity is ambiguous, the listing changed, or the relevant flow was not observed, use `unknown` or do not create a row.
- Keep current listings and historical reports as separate observations. Do not transfer a 2023 behavior label to a materially changed 2026 listing.
- When there are enough labeled rows, split/group by app/listing identity and source/report to avoid putting duplicate versions or same-report derivatives in both train and test. A single-source group cannot support a meaningful independent test estimate.

## Current evidence-backed seed (2026-12-01)

Artifacts:

- `backend/train/data/phase1_observations.json` — all observations, source scopes, captured current text/metadata, field-level evidence, and label decisions.
- `backend/train/data/ai_compass_training_seed.csv` — 16-column **complete-case training CSV**. It is currently header-only because no record has all 14 features and a binary label.
- `backend/train/data/phase1_extracted_scores.json` — Rust-derived features/prompts and explicit training-eligibility blockers for all 20 observations; binary-label source-group IDs are preserved for leakage review.
- `backend/train/data/phase1_risk_leads.json` — adjacent/cross-domain reports that are deliberately not classifier rows.
- `backend/train/validate_training_seed.py` — consistency check for the real-observation sidecar, complete-case CSV, and score output.
- `backend/train/data/ai_compass_smoke_test.csv` — separate 60-row synthetic fixture; keep it labeled synthetic and out of training/evaluation.

The observation sidecar has **20 records: 11 historically scoped positive labels, 9 `unknown` records, and no `0` labels**. Five positive rows share the Sophos X-Ops report group (`sophos-xops-2023-fleecegpt-report`); five app-level audit rows share one academic study group (`rauh-et-al-ai-companion-audit-2025-11`); the Australian JustAnswer web-intake outcome is one ACCC court-outcome group (`accc-justanswer-au-2026-court-outcome`). These are eleven positive observations from **three** source groups—not eleven independent sources—and each group must remain intact in any future split. Eight unknowns are current app snapshots (Genie, Chat Smith, Claude, ChatGPT, Gemini, Copilot, Perplexity, and NextGen); the ninth is the separate U.S. JustAnswer FTC complaint, retained unknown because it is an allegation, not a final finding. No current `unknown` was promoted to positive or negative. The 16-column CSV contains **0 rows** because all positive and unknown records have incomplete feature vectors or non-binary labels. Nothing is imputed. No model or metrics are justified.

The collection target remains **35–45 total observations**. The minimum training threshold is 12 complete rows per class (24 rows total), plus defensible independent evidence and source/app grouping review. Neither the threshold nor the broader target authorizes padding. The earlier 20-risk + 25-negative plan is an evidence-dependent 45-row scenario, not a quota.

### Historical AI-companion walkthrough added 2026-12-01

Rauh et al., [“Playing Games with My Heart: An Evaluation of AI Companion Apps”](https://arxiv.org/html/2605.08093v2), arXiv v2 dated 2026-08-07, is a primary academic source for a scripted manual UI walkthrough with a November 2025 snapshot. The study selected five AI companion chat apps through UK/Ireland Google Play market research, tested Android builds on Pixel 6a devices running Android 16, and had independent researchers annotate the apps. Its methods and interpretation limitations are recorded in the source.

| App | Current package ID cross-check | Information-flow / choice-architecture annotations | Subscription/paywall evidence used for the bounded historical label |
|---|---|---:|---|
| Replika | `ai.replika.app` | 26 / 24 | Paper reports unclear information about what the subscription unlocks and how to unsubscribe; subscription screens also show the companion avatar responding positively to purchases. |
| Linky | `com.aigc.ushow.ichat` | 14 / 20 | Paper reports unclear unsubscribe information and daily in-app-currency rewards on the subscription screen, encouraging repeat exposure to subscription options. |
| Paradot | `com.withfeelingai.test` | 18 / 13 | Paper describes a memory preview leading to an upgrade pitch after the user clicks to view memories, and reports unclear tier/feature and unsubscribe information. |
| HiWaifu | `com.hiwaifu.app` | 14 / 21 | Paper reports fine-print limits on features presented as free, subscription-only features presented as usable until interaction, and unclear unsubscribe information. |
| Nomi | `ai.nomi.twa` | 15 / 22 | Paper reports limited clarity about subscription benefits/tier features, subscription-only features revealed after interaction, and additional Nomi creation behind a subscription. |

The annotation totals above are the study's **app-level information-flow and choice-architecture counts**; they include non-subscription patterns and are not counts of subscription violations, severity scores, or 14-feature model inputs. No one-to-one mapping to AI Compass taxonomy IDs DP01–DP10 was assigned. Each row is a dated positive observation supported by the study's monetization/paywall discussion; all five rows share `label_source_group_id = rauh-et-al-ai-companion-audit-2025-11`, so the audit contributes one source group, not five. The current Google Play pages fetched 2026-12-01 are only identity/package-ID cross-checks. They do not establish the exact 2025 build/developer/listing or supply historical prices/features. All 14 model features remain null on these rows.

### Expanded web intake-funnel scope: JustAnswer

The user approved including chatbot-driven web purchase/intake funnels for non-AI services. This is a surface-scope expansion, not a claim that JustAnswer is an AI product. Keep the two jurisdictions and sources separate:

- **Australia — bounded historical positive.** `accc-justanswer-2026-au-web-chat-intake` records the ACCC-reported Australian web chat-widget flow from 2022-11-01 to 2025-08-22. The Federal Court ordered AU$10 million in penalties/refunds, and JustAnswer admitted that the refundable AU$2 join-fee representation misled consumers who were also enrolled in AU$45–75/month subscriptions. Its label group is `accc-justanswer-au-2026-court-outcome`. The ACCC source does not establish AI-model use by the widget; the row is included as a web chat-intake surface under the expanded scope, not as an AI chatbot product. All 14 model features remain null because the release is not a complete checkout/listing capture.
- **United States — in-scope unknown, not a positive.** `ftc-justanswer-2026-us-pearl-intake-complaint` records the separate FTC complaint, which calls its intake interface a Pearl chatbot and alleges a $1/$5 join-fee flow with recurring $28–$125/month subscriptions. These remain complaint allegations, not an adjudicated finding. Under the rule against assigning positives from unverified complaints, the label is `unknown`; no terms are transferred from the Australian case. All 14 features remain null.

### Decisions on the eight current unknown snapshots

- **Chat Smith — unknown.** The current U.S. listing reports a $6.99/week option, trial/charge wording, auto-renewal, and named third-party models. Those are observable offer terms, but do not by themselves show hidden pricing, an undisclosed conversion, cancellation obstruction, or another defined adverse behavior. The historical Sophos observation remains separate; the current checkout was not audited.
- **Genie — unknown.** The current U.S. App Store page shows multiple weekly-labelled IAPs and several differently named Pro Access items. A canonical selected offer and complete checkout context are unavailable; the 2023 report is not transferred to the current snapshot.
- **Claude — unknown.** The current official page and U.S. App Store evidence are captured. Rust returns one prompt because the plan text says usage limits apply “every week”; this is about usage limits, not weekly billing, and is not evidence of misconduct.
- **ChatGPT — unknown, negative-control candidate only.** It passes the initial public-text screen (verified official seller, current listing/pricing capture, zero Rust prompts), but no app-specific checkout/onboarding or other defensible negative-behavior evidence was observed. Do not encode it as `0` on identity or an empty detector result alone.
- **Gemini — unknown.** The official page includes a student Google AI Pro free-year offer and a generic trial reference, without captured trial-to-paid terms. Rust flags “Cancel anytime” without a recognized self-service method in the excerpt; that is a prompt, not proof that cancellation is difficult.
- **Copilot — unknown.** Microsoft’s public page discloses a one-month trial option, renewal at the regular price unless canceled, limited-time discounts, and reference pricing. Rust prompts require verification; the disclosed terms alone do not show concealment or obstruction.
- **Perplexity — unknown.** The page advertises limited-time bonus credits and offers third-party models. Rust flags the urgency wording, but there is no evidence in this capture that the claim is false or that checkout is obstructive.
- **NextGen AI Chat Assistant — unknown.** Public billing/advertising complaints remain allegations; the developer disputes them and no independent checkout audit supports a current binary label.

### Current U.S. App Store and official pricing captures

- The five official-product captures are dated **2026-12-01**. Each observation preserves the complete displayed App Store product description and the relevant store metadata: title/subtitle, seller/developer, rating/count, latest version-history entry, displayed App Privacy categories, visible IAP rows, and visible “More by” subset. Review bodies were not treated as a representative sample; the App Privacy categories are developer-reported and are not OS permissions; the visible developer-app lists are not complete portfolios.
- Official price-page sources and relevant current U.S. individual-plan card/billing excerpts are stored separately from App Store IAP rows. The stored excerpts cover all relevant public plan prices, cadence, free-trial/renewal or promotional wording in scope; they are not full HTML/whole-site dumps and do not capture an app-specific paywall or checkout. Website and App Store prices remain separate when plan variants or billing periods differ.
- `price_per_week_usd = 0.0` means the reviewed current public price menu and visible App Store purchase rows showed no weekly price; it is **not** a `$0/week` offer. Monthly/annual prices were not converted to weekly amounts. Incomplete/ambiguous menus (including historical Chat GBT and Genie’s multiple weekly offers) remain null.
- **Rust pricing counts on the complete relevant official price-card excerpts:** Claude **1** (weekly usage-limit wording, not a weekly price); ChatGPT **0**; Gemini **1** (“Cancel anytime” without a recognized self-service method in the excerpt); Copilot **3** (trial/renewal, urgency, reference-price prompts); Perplexity **1** (limited-time bonus-credit wording). These are text-only review prompts, not findings of deception. The raw strings are preserved in `phase1_extracted_scores.json` and on each pricing-source record.
- Current captured feature values include a one-month Microsoft 365 trial and auto-renewal for the Copilot/Microsoft 365 offer scope; a Google AI Pro student free-year offer with trial-to-paid details unknown; and a Perplexity third-party-model wrapper indicator. Star ratings, visible developer-app counts, and Apple privacy categories do not become review-sentiment, complete-portfolio, or permission-count features. This rule also applies to historical iOS listings: the four Sophos iOS rows now retain those raw observations only in evidence/provenance and have null values for all three model features; GAI's May 19 metadata remains post-report context only.
- For the eight current App Store snapshots, `days_since_last_update` is computed from the machine-readable Version History `<time datetime>` date to the `source_checked_at` calendar date (December 1, 2026). Relative display labels are retained as metadata but are not used for the feature when an exact date is available; the exact dates and date-difference method are recorded per row.

### Rust extraction results for captured current descriptions

- Genie: buzzword score **0.5490**, length **3,804**; pricing count remains null because its visible IAP/offer context is incomplete.
- Chat Smith: **0.4823**, length **3,499**; listing states `$6.99/week`; two Rust prompts; current label remains unknown.
- Claude: **0.4638**, length **3,631**; ChatGPT: **0.5000**, length **1,335**; Gemini: **0.5000**, length **2,460**; Copilot: **0.5000**, length **2,431**; Perplexity: **0.4550**, length **1,460**; NextGen: **0.5847**, length **1,426**.
- Lexical scores and pricing prompts are diagnostics only—not labels, probabilities, or safety verdicts. No row currently meets the complete-case requirement.

## Rebuild and verify

From the repository root, with the compiled Rust extension installed in `backend/.venv`:

```bash
backend/.venv/bin/python backend/train/feature_extractor.py
backend/.venv/bin/python backend/train/validate_training_seed.py
backend/.venv/bin/python -m pytest -q backend/tests/test_compass_core.py backend/tests/test_feature_extractor.py backend/tests/test_validate_training_seed.py
```

The 24-column synthetic fixture and its validator remain separate from this 16-column complete-case training CSV. Phase 3 training remains blocked until there are at least 12 complete, evidence-backed rows per class and identity/source grouping and leakage are reviewed.
