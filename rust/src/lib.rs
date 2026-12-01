use pyo3::prelude::*;
use std::collections::HashSet;

// Matching is case-insensitive and phrase-aware. Hyphens/punctuation become
// token separators, so "game-changing" matches "game changing" without
// matching accidental substrings such as "agi" inside "imagination".
const HYPE_WORDS: &[&str] = &[
    "revolutionary",
    "unprecedented",
    "game-changing",
    "game changer",
    "world-class",
    "next-gen",
    "next generation",
    "best-in-class",
    "state-of-the-art",
    "smartest",
    "most advanced",
    "beats gpt-4",
    "beats gpt4",
    "surpasses chatgpt",
    "unlimited",
    "sentient",
    "conscious",
    "agi",
    "artificial general intelligence",
    "unmatched",
    "industry-leading",
    "breakthrough",
    "cutting-edge",
    "disruptive",
    "superhuman",
    "mind-blowing",
    "lightning fast",
    "lightning-fast",
    "instantly",
    "effortlessly",
    "guaranteed",
    "proven",
    "exclusive",
    "proprietary",
    "patent-pending",
    "10x",
    "100x",
    "best ai",
    "most powerful",
    "most intelligent",
    "#1 ai",
];

const SUBSTANCE_WORDS: &[&str] = &[
    "benchmark",
    "accuracy",
    "latency",
    "tokens",
    "context window",
    "fine-tuned",
    "fine tuning",
    "fine-tuning",
    "evaluation",
    "mmlu",
    "humaneval",
    "open source",
    "parameters",
    "dataset",
    "reproducible",
    "peer-reviewed",
    "arxiv",
    "github",
    "api",
    "model card",
    "research",
    "tested",
    "measured",
    "performance",
    "throughput",
    "f1 score",
    "precision",
    "recall",
    "temperature",
    "inference",
    "quantized",
    "gguf",
    "open weights",
    "mit license",
    "apache license",
    "cc-by",
];

/// Normalize text to lowercase alphanumeric tokens, retaining `#` for terms
/// such as "#1 AI". Punctuation and hyphens delimit words.
fn tokenize(text: &str) -> Vec<String> {
    let lowered = text.to_lowercase();
    lowered
        .split(|ch: char| !ch.is_alphanumeric() && ch != '#')
        .filter(|token| !token.is_empty())
        .map(str::to_owned)
        .collect()
}

/// Return true when `phrase` occurs as a contiguous sequence of normalized
/// tokens. Matching whole phrases avoids false hits from arbitrary substrings.
fn contains_phrase(tokens: &[String], phrase: &str) -> bool {
    let needle = tokenize(phrase);
    if needle.is_empty() || needle.len() > tokens.len() {
        return false;
    }

    tokens.windows(needle.len()).any(|window| {
        window
            .iter()
            .zip(needle.iter())
            .all(|(actual, expected)| actual == expected)
    })
}

fn count_present_terms(tokens: &[String], terms: &[&str]) -> usize {
    terms
        .iter()
        .filter(|&&term| contains_phrase(tokens, term))
        .count()
}

/// Score how hype-heavy a description is relative to the listed substance
/// terms. Returns a heuristic in `[0.0, 1.0]`: 0.0 is substance-leaning,
/// 0.5 is neutral/no matched terms, and 1.0 is hype-leaning.
///
/// This is a lexical feature, not a probability, quality judgment, or scam
/// verdict. Its scale/threshold must be validated on real, labeled data before
/// being used to make user-facing classifications.
#[pyfunction]
fn score_buzzword_density(description: &str) -> f64 {
    let tokens = tokenize(description);
    let total_words = tokens.len();

    // No text or no signal is neutral. In particular, missing text must not be
    // interpreted as evidence of either hype or technical substance.
    if total_words == 0 {
        return 0.5;
    }

    // Each vocabulary phrase contributes at most one hit, regardless of how
    // many times it is repeated in the description.
    let hype_hits = count_present_terms(&tokens, HYPE_WORDS);
    let substance_hits = count_present_terms(&tokens, SUBSTANCE_WORDS);

    let hype_ratio = hype_hits as f64 / total_words as f64;
    let substance_ratio = substance_hits as f64 / total_words as f64;
    let raw_score = (hype_ratio - substance_ratio) * 20.0;
    ((raw_score + 1.0) / 2.0).clamp(0.0, 1.0)
}

fn contains_any_phrase(tokens: &[String], phrases: &[&str]) -> bool {
    phrases
        .iter()
        .any(|&phrase| contains_phrase(tokens, phrase))
}

/// Detect pricing-related text signals in a listing/paywall excerpt.
///
/// The returned strings are review prompts, not findings that a practice is
/// deceptive or illegal. The function only sees the supplied text; it cannot
/// establish the full price screen, whether terms were disclosed elsewhere, or
/// whether an urgency/reference-price claim is true.
#[pyfunction]
fn detect_pricing_dark_patterns(pricing_text: &str) -> Vec<String> {
    let text = pricing_text.to_lowercase();
    let tokens = tokenize(&text);
    let mut detected: Vec<String> = Vec::new();

    // 1. Weekly billing interval. Weekly billing alone is not a dark pattern;
    // this signal prompts a transparent total-cost comparison.
    let weekly_signals = [
        "per week",
        "billed weekly",
        "week only",
        "weekly",
        "each week",
        "every week",
    ];
    let has_weekly_slash = text.contains("/week") || text.contains("/wk");
    let has_weekly_price_phrase =
        (text.contains('$') || text.contains('£') || text.contains('€') || text.contains('₹'))
            && contains_any_phrase(&tokens, &["a week"]);
    if has_weekly_slash || has_weekly_price_phrase || contains_any_phrase(&tokens, &weekly_signals)
    {
        detected.push("Weekly billing interval mentioned (review total cost)".to_string());
    }

    // 2. Trial-to-paid/renewal wording. It indicates a term to verify, not that
    // the term was hidden or inadequately disclosed.
    let trial_conversion_signals = [
        "trial will convert",
        "trial will automatically convert",
        "trial automatically converts",
        "trial converts",
        "automatically charged",
        "auto-renews after",
        "auto renews after",
        "charged after trial",
        "subscription begins after",
        "renews at the end of the trial",
        "renews after the trial",
        "then you will be charged",
        "automatically becomes",
        "automatic subscription",
        "automatic subscriptions",
        "kicks in automatically",
        "automatically kicks in",
        "auto-renewing",
        "auto renewing",
        "subscriptions auto-renew",
        "subscriptions auto renew",
        "automatically renews",
        "renews automatically",
    ];
    let has_trial = contains_any_phrase(&tokens, &["trial", "free trial"]);
    let has_cancel_before_trial = contains_any_phrase(&tokens, &["cancel before"]) && has_trial;
    let has_trial_end_charge = has_trial
        && contains_any_phrase(
            &tokens,
            &[
                "after the trial ends",
                "after trial ends",
                "after the free trial",
            ],
        )
        && contains_any_phrase(&tokens, &["charged", "payment", "subscription", "billed"]);
    if contains_any_phrase(&tokens, &trial_conversion_signals)
        || has_cancel_before_trial
        || has_trial_end_charge
    {
        detected.push("Trial/renewal wording present (verify disclosure)".to_string());
    }

    // 3. Monthly/weekly recurring price text without an annual-price mention.
    // This says only that annual wording is absent from this excerpt.
    let recurring_interval_signals = [
        "per week",
        "billed weekly",
        "weekly",
        "per month",
        "monthly",
        "per mo",
        "per year",
        "yearly",
        "annual",
    ];
    let has_weekly_interval = has_weekly_slash || contains_any_phrase(&tokens, &weekly_signals);
    let has_monthly_interval = text.contains("/mo")
        || text.contains("/month")
        || contains_any_phrase(&tokens, &["per month", "monthly", "per mo"]);
    let has_annual_wording = text.contains("/yr")
        || text.contains("/year")
        || contains_any_phrase(
            &tokens,
            &["per year", "yearly", "annual", "annually", "a year"],
        );
    let has_recurring_price_context = has_weekly_interval
        || has_monthly_interval
        || contains_any_phrase(&tokens, &recurring_interval_signals);
    if has_recurring_price_context && !has_annual_wording {
        detected.push("No annual-price wording in the supplied text".to_string());
    }

    // 4. Cancellation statement without a clear method, or with an explicitly
    // support-dependent method. The actual cancellation flow still needs review.
    let cancel_claim = contains_any_phrase(
        &tokens,
        &["cancel anytime", "cancel any time", "cancel at any time"],
    );
    let support_dependent_cancel = contains_any_phrase(
        &tokens,
        &[
            "contact support to cancel",
            "email support to cancel",
            "call support to cancel",
            "contact support for cancellation",
        ],
    );
    let visible_cancel_method = contains_any_phrase(
        &tokens,
        &[
            "settings",
            "account",
            "app store",
            "play store",
            "manage subscription",
            "subscription settings",
        ],
    );
    if cancel_claim && (!visible_cancel_method || support_dependent_cancel) {
        detected.push(
            "Cancellation claim without a clear self-service method in the supplied text"
                .to_string(),
        );
    }

    // 5. Urgency/scarcity wording; the detector cannot prove that the claim is
    // false, so the output asks for verification.
    let urgency_signals = [
        "offer expires",
        "limited time",
        "today only",
        "only today",
        "ends soon",
        "last chance",
        "hurry",
        "act now",
        "don't miss",
        "dont miss",
        "selling fast",
    ];
    if contains_any_phrase(&tokens, &urgency_signals) {
        detected.push("Urgency/scarcity language present (verify the claim)".to_string());
    }

    // 6. Reference-price wording; it does not establish that the reference price
    // is false or inflated.
    let reference_price_signals = ["worth", "valued at", "originally", "was", "rrp"];
    let has_reference_price = contains_any_phrase(&tokens, &reference_price_signals)
        && (text.contains('$') || text.contains('£') || text.contains('€') || text.contains('₹'));
    if has_reference_price {
        detected.push("Reference-price wording present (verify the original price)".to_string());
    }

    // 7. Permission language in a pricing excerpt. A permission request is not
    // inherently improper; inspect the purpose and consent screen.
    let checkout_permission_signals = [
        "allow access",
        "enable notifications",
        "allow notifications",
        "grant permission",
    ];
    if contains_any_phrase(&tokens, &checkout_permission_signals) {
        detected
            .push("Permission wording present in pricing text (inspect consent flow)".to_string());
    }

    // 8. A tier name with no feature details in the supplied excerpt. This is
    // a missing-context signal, not evidence that the plan is deceptive.
    let vague_tiers = [
        "premium",
        "pro",
        "ultimate",
        "elite",
        "platinum",
        "gold plan",
        "vip",
    ];
    let has_feature_detail = contains_any_phrase(
        &tokens,
        &[
            "include",
            "includes",
            "features",
            "feature list",
            "access to",
            "benefits",
            "perks",
            "what is included",
            "unlock",
        ],
    );
    if contains_any_phrase(&tokens, &vague_tiers) && !has_feature_detail {
        detected
            .push("Tier name present; feature details not visible in supplied text".to_string());
    }

    detected
}

const SENSITIVE_REVIEW_PERMISSIONS: &[&str] = &[
    "READ_CONTACTS",
    "READ_CALL_LOG",
    "READ_SMS",
    "ACCESS_FINE_LOCATION",
    "ACCESS_COARSE_LOCATION",
    "ACCESS_BACKGROUND_LOCATION",
    "PROCESS_OUTGOING_CALLS",
    "READ_PHONE_STATE",
    "SEND_SMS",
    "RECEIVE_SMS",
    "USE_BIOMETRIC",
    "USE_FINGERPRINT",
    "READ_CALENDAR",
    "WRITE_CALENDAR",
];

fn expected_permissions_for(category: &str) -> &'static [&'static str] {
    match category {
        "ai_chat" => &[
            "INTERNET",
            "VIBRATE",
            "RECEIVE_BOOT_COMPLETED",
            "BILLING",
            "ACCESS_NETWORK_STATE",
            "WAKE_LOCK",
        ],
        "ai_writing" => &[
            "INTERNET",
            "VIBRATE",
            "BILLING",
            "READ_EXTERNAL_STORAGE",
            "ACCESS_NETWORK_STATE",
            "WAKE_LOCK",
        ],
        "ai_image" => &[
            "INTERNET",
            "BILLING",
            "READ_EXTERNAL_STORAGE",
            "WRITE_EXTERNAL_STORAGE",
            "CAMERA",
            "ACCESS_NETWORK_STATE",
            "WAKE_LOCK",
        ],
        "ai_productivity" => &[
            "INTERNET",
            "BILLING",
            "READ_EXTERNAL_STORAGE",
            "WRITE_EXTERNAL_STORAGE",
            "RECEIVE_BOOT_COMPLETED",
            "ACCESS_NETWORK_STATE",
            "WAKE_LOCK",
            "VIBRATE",
        ],
        "ai_voice" => &[
            "INTERNET",
            "BILLING",
            "RECORD_AUDIO",
            "VIBRATE",
            "ACCESS_NETWORK_STATE",
            "WAKE_LOCK",
            "MODIFY_AUDIO_SETTINGS",
        ],
        // Unknown categories use a deliberately small baseline. This is a
        // heuristic allowlist, not proof that additional permissions are bad.
        _ => &["INTERNET", "BILLING", "ACCESS_NETWORK_STATE"],
    }
}

fn canonical_permission(permission: &str) -> String {
    permission
        .trim()
        .rsplit(|ch| ch == '.' || ch == ':')
        .next()
        .unwrap_or("")
        .trim()
        .to_ascii_uppercase()
}

/// Calculate a permission review ratio and return the specific permissions
/// that need contextual review.
///
/// The score is `flagged unique permissions / supplied unique permissions`.
/// It is not a probability or an abuse finding. An empty input returns `(0.0,
/// [])` for API compatibility, but means that no permission evidence was
/// supplied—not that the app is safe.
#[pyfunction]
fn score_permission_anomaly(app_category: &str, permissions: Vec<String>) -> (f64, Vec<String>) {
    let category = app_category.trim().to_ascii_lowercase();
    let expected = expected_permissions_for(&category);

    let mut seen: HashSet<String> = HashSet::new();
    let normalized: Vec<String> = permissions
        .iter()
        .map(|permission| canonical_permission(permission))
        .filter(|permission| !permission.is_empty() && seen.insert(permission.clone()))
        .collect();

    if normalized.is_empty() {
        return (0.0, Vec::new());
    }

    let mut unexpected = Vec::new();
    for permission in &normalized {
        if SENSITIVE_REVIEW_PERMISSIONS.contains(&permission.as_str()) {
            unexpected.push(format!(
                "{} (context-sensitive permission; review necessity for this feature)",
                permission
            ));
        } else if !expected.contains(&permission.as_str()) {
            unexpected.push(format!(
                "{} (not in the {} baseline; verify use case)",
                permission,
                if category.is_empty() {
                    "default"
                } else {
                    &category
                }
            ));
        }
    }

    let anomaly_score = unexpected.len() as f64 / normalized.len() as f64;
    (anomaly_score.clamp(0.0, 1.0), unexpected)
}

#[pymodule]
fn compass_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(score_buzzword_density, m)?)?;
    m.add_function(wrap_pyfunction!(detect_pricing_dark_patterns, m)?)?;
    m.add_function(wrap_pyfunction!(score_permission_anomaly, m)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn buzzword_score_is_neutral_on_empty_and_bounded() {
        assert_eq!(score_buzzword_density(""), 0.5);
        for input in [
            "",
            "just words",
            "#1 AI, next-gen",
            "MMLU benchmark accuracy",
        ] {
            let score = score_buzzword_density(input);
            assert!((0.0..=1.0).contains(&score));
        }
    }

    #[test]
    fn buzzword_score_is_case_insensitive_and_directional() {
        let hype = "REVOLUTIONARY, game-changing AI. Unlimited answers, guaranteed.";
        let substance = "Reproducible benchmark evaluation; measured accuracy and latency.";
        assert!(score_buzzword_density(hype) > score_buzzword_density(substance));
    }

    #[test]
    fn buzzword_phrase_matching_uses_word_boundaries() {
        assert_eq!(score_buzzword_density("Use imagination to plan."), 0.5);
        assert!(score_buzzword_density("Artificial general intelligence") > 0.5);
    }

    #[test]
    fn clean_pricing_excerpt_has_no_review_signals() {
        let clean = "$20/month or $199/year. Manage your subscription in Account Settings.";
        assert!(detect_pricing_dark_patterns(clean).is_empty());
    }

    #[test]
    fn pricing_excerpt_returns_cautious_review_signals() {
        let dirty = "Try FREE for 3 days. Cancel before trial ends or you will be automatically charged $4.99/week. Limited time offer — act now! Get PRO access.";
        let signals = detect_pricing_dark_patterns(dirty);
        assert!(signals
            .iter()
            .any(|s| s.starts_with("Weekly billing interval")));
        assert!(signals
            .iter()
            .any(|s| s.starts_with("Trial/renewal wording")));
        assert!(signals
            .iter()
            .any(|s| s.starts_with("No annual-price wording")));
        assert!(signals
            .iter()
            .any(|s| s.starts_with("Urgency/scarcity language")));
        assert!(signals.iter().any(|s| s.starts_with("Tier name present")));
    }

    #[test]
    fn pricing_matching_covers_reported_weekly_and_trial_phrasings() {
        let examples = [
            "The three-day trial is a monthly $10 subscription that kicks in automatically after the trial ends; alternatively pay $30 a year.",
            "The free three-day trial automatically becomes a $6 US weekly subscription fee.",
            "A free-trial signup with automatic subscriptions at $8 a week.",
            "A free trial or immediate subscription offer: $7 a week (totaling $364 a year), or $70 a year.",
            "Weekly ($6.99), monthly ($9.99), or yearly ($49.99). After the free trial, payment is charged. Subscriptions auto-renew unless canceled.",
        ];

        for example in &examples[1..] {
            let signals = detect_pricing_dark_patterns(example);
            assert!(
                signals
                    .iter()
                    .any(|s| s.starts_with("Weekly billing interval")),
                "missing weekly signal for: {example}"
            );
        }
        let genie = detect_pricing_dark_patterns(examples[3]);
        assert!(
            !genie
                .iter()
                .any(|s| s.starts_with("No annual-price wording")),
            "a year-denominated offer should satisfy annual wording"
        );
        let chat_gbt = detect_pricing_dark_patterns(examples[0]);
        assert!(
            chat_gbt
                .iter()
                .any(|s| s.starts_with("Trial/renewal wording")),
            "kicks-in-after-trial wording should trigger a review prompt"
        );
    }

    #[test]
    fn cancellation_claim_is_not_flagged_when_method_is_shown() {
        let text = "Cancel anytime in Account Settings.";
        assert!(detect_pricing_dark_patterns(text).is_empty());
    }

    #[test]
    fn permissions_are_normalized_deduplicated_and_contextual() {
        let (score, flags) = score_permission_anomaly(
            "ai_chat",
            vec![
                "android.permission.INTERNET".to_string(),
                "com.android.vending.BILLING".to_string(),
                "VIBRATE".to_string(),
                "READ_CONTACTS".to_string(),
                "android.permission.READ_CONTACTS".to_string(),
            ],
        );
        assert_eq!(score, 0.25);
        assert_eq!(flags.len(), 1);
        assert!(flags[0].starts_with("READ_CONTACTS (context-sensitive"));
    }

    #[test]
    fn empty_permissions_return_zero_and_no_flags() {
        assert_eq!(score_permission_anomaly("ai_chat", vec![]), (0.0, vec![]));
    }
}
