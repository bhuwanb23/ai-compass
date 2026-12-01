# Phase 1 — Candidate Case Review

**Reviewed:** 2026-12-01

**Purpose:** Record scope, case-level evidence, and source-group decisions before admitting observations to the subscription/dark-pattern seed.

## Decision summary

| Candidate | Decision | Why |
|---|---|---|
| Rauh et al., AI companion app walkthrough | **Admitted: five historical positive app observations, one source group** | Primary academic manual UI evaluation of five AI companion chat apps; app-specific monetization/paywall/cancellation evidence. The five rows are correlated through one study and must stay together in any future split. |
| JustAnswer — Australian ACCC case | **Admitted: one bounded historical positive web-intake observation, one source group** | The user expanded scope to web chat-driven purchase/intake funnels for non-AI services. The ACCC reports a Federal Court outcome and JustAnswer admission. The ACCC calls the Australian surface a chat widget; AI/model use is not established. |
| JustAnswer — U.S. FTC complaint | **In-scope unknown observation; no binary label** | The complaint calls its separate U.S. intake interface a Pearl chatbot, but allegations are not a final finding and AI-model use is not established. Keep it separate from the Australian outcome and do not label it positive. |
| Mac Observer report on four Mac App Store listings | **Not admitted; retain for follow-up** | One article describes four listings as one operation, but listing IDs and mapping of reported UI/model behavior to each listing are not established in the captured evidence. Do not count four listings as four sources. |
| Mashable 2023 report on desktop ChatGPT lookalikes | **Not admitted; retain for follow-up** | Search-result text describes two named desktop apps and paywall/close-control friction, but the direct article fetch returned HTTP 403 and current listing IDs/evidence were not verified. One article is one source group. Price alone is not a label. |
| DoNotPay FTC matter | **Excluded from this label set** | Evidence surfaced concerns capability claims, not subscription or paywall UI behavior; the primary complaint PDF was not retrieved. |
| Replika advocacy petition | **Not used for a subscription label** | Retrieved sections focus on alleged health, finance, and language-learning advertising claims. It is an advocacy filing, not a regulator finding; date/source scope still needs reconciliation. |
| WIRED/HBS reporting on farewell pressure | **Not used for a subscription UI label** | Conversational goodbye/relationship pressure is relevant to companion safety, but does not establish subscription-screen or cancellation-flow friction under the current matrix. |

## Scope decision: include web chat-driven intake funnels

The user selected **Include web intake bots**: AI Compass may include chatbot-driven web purchase/intake funnels even when the underlying service is not an AI product. This is a surface-scope expansion; it does not reclassify the underlying company/service as an AI chatbot product. Keep jurisdictions, flow dates, legal status, and source groups separate. For JustAnswer, the Australian ACCC source calls the surface a website chat widget; the separate U.S. FTC complaint calls its surface a Pearl chatbot. Neither source establishes AI-model use, and neither flow is treated as current behavior.

## Admitted academic AI-companion audit

Rauh et al., [“Playing Games with My Heart: An Evaluation of AI Companion Apps”](https://arxiv.org/html/2605.08093v2), arXiv v2 dated 2026-08-07, reports a scripted manual walkthrough with a **November 2025** snapshot of Replika, Linky, Paradot, HiWaifu, and Nomi. The study used Android 16 on Google Pixel 6a devices and had app annotations conducted by researchers; its product-selection work searched UK/Ireland Google Play markets. The paper documents subscription, monetization, paywall, and cancellation-information concerns in addition to other UI patterns.

| App | App-level information-flow / choice-architecture annotation totals | Subscription/paywall evidence used for the bounded historical label |
|---|---:|---|
| Replika | 26 / 24 | The paper reports unclear information about what the subscription unlocks and how to unsubscribe; it also describes the companion avatar on subscription screens responding positively to purchases. |
| Linky | 14 / 20 | The paper reports unclear unsubscribe information and daily in-app-currency rewards on the subscription screen, repeatedly exposing subscription options. |
| Paradot | 18 / 13 | A memory preview leads to an upgrade pitch after the user clicks to view the memories; the paper also reports unclear tier/feature and unsubscribe information. |
| HiWaifu | 14 / 21 | The paper reports fine-print limits on features presented as free, subscription-only features shown as usable until interaction, and unclear unsubscribe information. |
| Nomi | 15 / 22 | The paper reports limited clarity about subscription benefits/tier features, subscription-only features revealed after interaction, and additional Nomi creation behind a subscription. |

The table totals are the paper’s broad **app-level** information-flow and choice-architecture annotation counts. They include patterns beyond subscriptions and are not subscription-event counts, severity scores, or AI Compass features. No one-to-one mapping from the paper’s taxonomy to AI Compass DP01–DP10 was made. The positive labels are bounded to the reported historical app UI evidence; they are not legal conclusions or claims about current behavior.

All five records use `label_source_group_id = rauh-et-al-ai-companion-audit-2025-11`. This is one independent academic source group, not five independent sources. It is distinct from the Sophos X-Ops report group; keep each entire group together in any future train/test split. Current Google Play pages fetched on 2026-12-01 were used only to cross-check current package IDs and titles; they do not prove the exact November 2025 build, developer, listing text, prices, or behavior. All 14 model features for these audit rows remain null.

## JustAnswer: separate Australian outcome and U.S. complaint

The [ACCC’s 8 July 2026 release](https://www.accc.gov.au/media-release/justanswer-to-pay-10m-in-penalties-for-misleading-pricing-representations-and-misleading-affiliation-claims) reports that the Federal Court ordered JustAnswer to pay AU$10 million in penalties and ordered refunds. For Australian consumers from approximately 1 November 2022 through 22 August 2025, the website chat widget said consumers could join for a refundable AU$2 while the service also enrolled them in AU$45–75 monthly subscriptions. The ACCC says JustAnswer admitted that representing AU$2 as the total price was misleading under Australian Consumer Law.

Under the expanded scope, this is a **bounded historical positive** for the Australian web chat-intake surface (`accc-justanswer-2026-au-web-chat-intake`, source group `accc-justanswer-au-2026-court-outcome`). The ACCC describes the widget and pricing outcome but does not establish that the widget used an AI model. No present-day behavior is inferred, and all 14 model features remain null because the release is not a complete listing/offer-flow capture.

The separate [FTC January 2026 complaint](https://www.ftc.gov/system/files/ftc_gov/pdf/JustAnswerComplaint_FILED.pdf) calls its U.S. intake interface a Pearl chatbot and alleges that a nominal $1 or $5 join fee led to ongoing monthly subscriptions reportedly ranging from $28 to $125, with recurring terms not clearly disclosed. The complaint is now represented as a distinct **in-scope `unknown` record** (`ftc-justanswer-2026-us-pearl-intake-complaint`). It remains an allegation, not a final finding; under the project rule against labeling from unverified complaints, no binary label is assigned. Do not merge this U.S. flow or its alleged terms with the Australian court outcome.

## Other candidate reporting

- The [Mac Observer report](https://www.macobserver.com/news/fake-developers-are-running-a-chatgpt-scam-on-the-mac-app-store/) groups four similar listings under one alleged operation and reporting chain. It reports a “Continue to Free” button leading to a payment demand and a model selector/traffic discrepancy for one app, but the captured article does not provide individual listing IDs or a reliable mapping of each behavior to each listing. The four listings are not four independent source groups. A follow-up would need recoverable listing identities and attributable app-level evidence.
- The [Mashable article](https://mashable.com/article/chatgpt-beware-shady-knockoff-apps-app-store) search excerpt describes two desktop apps whose paywalls lacked an obvious close control, with a tiny “Skip Offer” control on one. Direct page retrieval returned HTTP 403; the search excerpt alone was not used to create product rows. Recover the article and store IDs or direct evidence before reconsidering.
- The DoNotPay result surfaced in research is about capability claims, not subscription UI. The Replika petition is about advertising claims, and the WIRED/HBS lead concerns conversational farewell pressure. None supplies a subscription-flow label for this matrix.

## Dataset impact and next gate

The observation sidecar now contains **20 records: 11 positive historical observations, 9 `unknown` records, and 0 negatives**. The positive rows belong to three source groups: five Sophos observations, five rows from the academic audit, and one Australian ACCC court-outcome record. The U.S. FTC complaint is an additional unknown, not a positive. The complete-case training CSV remains header-only with **0 rows**; all features on the two new JustAnswer records are null. No model was trained and no performance metric is justified.

Next, collect independent, dated in-scope positive groups and defensible negative-control evidence. Do not train until both classes meet the complete-case threshold and all source/app groups have a leakage-safe split. The five academic rows expand evidence coverage but count as one source group; the Australian JustAnswer outcome adds one positive source group, not a full independent test set.
