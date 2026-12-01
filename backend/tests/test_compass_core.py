"""Smoke tests for the compiled Rust `compass_core` extension.

Build/install the extension first from `rust/` with the backend virtualenv
active, then run `python -m pytest backend/tests/test_compass_core.py`.
"""

import compass_core


def test_buzzword_score_empty_is_neutral_and_scores_are_bounded():
    assert compass_core.score_buzzword_density("") == 0.5
    for text in (
        "just words",
        "#1 AI, next-gen",
        "MMLU benchmark accuracy",
        "Reproducible evaluation with measured latency",
    ):
        score = compass_core.score_buzzword_density(text)
        assert 0.0 <= score <= 1.0


def test_buzzword_score_is_case_insensitive_and_directional():
    hype = (
        "The most REVOLUTIONARY AI ever created. "
        "Unprecedented intelligence that surpasses ChatGPT. "
        "Unlimited usage guaranteed. Game-changing technology."
    )
    substance = (
        "Fine-tuned on the MMLU benchmark dataset. "
        "Open source model with reproducible evaluation. "
        "API access with measured latency and throughput."
    )
    assert compass_core.score_buzzword_density(hype) > compass_core.score_buzzword_density(substance)


def test_buzzword_matching_uses_phrase_boundaries():
    assert compass_core.score_buzzword_density("Use imagination to plan.") == 0.5
    assert compass_core.score_buzzword_density("Artificial general intelligence") > 0.5


def test_clean_pricing_text_has_no_signals():
    clean = "$20/month or $199/year. Manage your subscription anytime in Account Settings."
    assert compass_core.detect_pricing_dark_patterns(clean) == []


def test_pricing_text_returns_cautious_signal_labels():
    dirty = (
        "Try FREE for 3 days. Cancel before trial ends or you will be automatically "
        "charged $4.99/week. Limited time offer — act now! Get PRO access."
    )
    signals = compass_core.detect_pricing_dark_patterns(dirty)
    assert any(signal.startswith("Weekly billing interval") for signal in signals)
    assert any(signal.startswith("Trial/renewal wording") for signal in signals)
    assert any(signal.startswith("No annual-price wording") for signal in signals)
    assert any(signal.startswith("Urgency/scarcity language") for signal in signals)
    assert any(signal.startswith("Tier name present") for signal in signals)
    assert all("without warning" not in signal.lower() for signal in signals)


def test_cancel_claim_with_clear_method_is_not_flagged():
    assert compass_core.detect_pricing_dark_patterns(
        "Cancel anytime in Account Settings."
    ) == []


def test_permission_anomaly_normalizes_names_and_deduplicates():
    score, flags = compass_core.score_permission_anomaly(
        "ai_chat",
        [
            "android.permission.INTERNET",
            "com.android.vending.BILLING",
            "VIBRATE",
            "READ_CONTACTS",
            "android.permission.READ_CONTACTS",
        ],
    )
    assert score == 0.25
    assert len(flags) == 1
    assert flags[0].startswith("READ_CONTACTS (context-sensitive permission")


def test_permission_anomaly_empty_input_is_no_evidence_not_a_safety_finding():
    score, flags = compass_core.score_permission_anomaly("ai_chat", [])
    assert score == 0.0
    assert flags == []


def test_permission_anomaly_normal_permissions_have_no_flags():
    score, flags = compass_core.score_permission_anomaly(
        "ai_chat", ["INTERNET", "BILLING", "VIBRATE"]
    )
    assert score == 0.0
    assert flags == []
