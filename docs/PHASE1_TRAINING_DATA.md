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
| 1 | `price_per_week_usd` | float | Explicit weekly USD plan price from the captured listing/offer. A non-weekly monthly or annual price is not converted to a weekly price. If multiple weekly product variants make the selected value ambiguous, leave blank and explain in the evidence manifest. |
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

- Unknown values remain null in the observation JSON and blank in the training CSV. The extractor does not silently replace unknown with zero, a generic median, or a guessed default.
- The matrix contains no provenance columns by design. Every training row maps to a stable `record_id` in the sidecar, which carries product/store identity, source URL/title, capture date, observation date, field-level evidence, label rationale, and uncertainty.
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

- `backend/train/data/phase1_observations.json` — curated records and field-level provenance.
- `backend/train/data/ai_compass_training_seed.csv` — generated 16-column model matrix.
- `backend/train/data/phase1_extracted_scores.json` — Rust-derived scores/signals and extracted features.
- `backend/train/data/ai_compass_smoke_test.csv` — separate 60-row synthetic fixture; keep it labeled synthetic and out of training/evaluation.

The current seed has **7 observations: 5 historical risk labels and 2 unknown current App Store snapshots; it has no `0` labels and is not trainable**. The requested initial target of 20 risk observations and 25 negative controls is not met. The five positive labels all come from the same May 2023 Sophos X-Ops report, so they are neither independent sources nor a sufficient positive class. The two current snapshots are not negative examples. Do not pad to the target with identity-only records or unverified allegations. No accuracy, CV, test metric, or model selection can be claimed.

The current App Store snapshots were fetched on 2026-12-01. `Genie` (ID `1658377526`) has current listing text but several weekly IAP products, so a single canonical weekly price is not selected. ID `1559479889` is currently titled `Chat Smith: AI Chatbot & Agent` with developer `Chat Smith OpCo`; Sophos described that same numeric listing ID as `AI Smith` in 2023. The two temporal observations are kept separate, and no current risk label is inherited from the historical report.

### Rust extraction results for captured current descriptions

- Genie listing: buzzword score **0.5490**, description length **3,804** characters. Its IAP-only excerpt yields review prompts, but that excerpt is not a complete pricing flow, so `pricing_dark_pattern_count` is blank.
- Chat Smith listing: buzzword score **0.4823**, description length **3,499** characters; listed weekly price `$6.99`, free trial and auto-renew terms, and a captured latest-update date 20 days before the check. The complete listing price block produces two cautious Rust prompts (weekly interval and trial/renewal wording). These prompts do not establish that the pricing is deceptive; the record label remains `unknown`.
- The buzzword formula remains the Phase 2 lexical formula. These observations are features only—not evidence of scam status, probability calibration, or model performance.

## Rebuild and verify

From the repository root, with the compiled Rust extension installed in `backend/.venv`:

```bash
backend/.venv/bin/python backend/train/feature_extractor.py
backend/.venv/bin/python -m pytest -q backend/tests/test_compass_core.py backend/tests/test_feature_extractor.py
```

The 24-column synthetic fixture and validator remain separate from this 16-column real-observation seed. Phase 3 training remains blocked until evidence-backed examples exist for both classes and missingness/identity leakage are reviewed.
