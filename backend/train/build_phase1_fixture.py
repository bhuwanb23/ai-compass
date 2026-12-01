"""Build the clearly synthetic Phase 1 CSV smoke-test fixture.

This fixture validates schema and parser behavior only. It contains no real app
listings, no real prices/permissions/reviews, and must not be used for training
or reported as model evaluation.
"""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "backend" / "train" / "data" / "ai_compass_smoke_test.csv"
GENERATED_AT = "2026-12-01"

COLUMNS = [
    "record_id",
    "profile_group",
    "app_name",
    "platform",
    "category",
    "origin_type",
    "source_url",
    "source_checked_at",
    "listing_text",
    "price_text",
    "price_per_week_usd",
    "permission_list",
    "permission_count",
    "review_sentiment",
    "review_count",
    "buzzword_density",
    "free_trial_flag",
    "auto_convert_flag",
    "pricing_pattern_count",
    "description_length",
    "developer_other_apps_count",
    "days_since_last_update",
    "label",
    "label_rationale",
]

# Group examples are intentionally abstract and generated. Values are only
# useful for testing types, null handling, class values, and row counts.
GROUPS = {
    "A": {
        "count": 4,
        "label": "risk",
        "category": "chat",
        "texts": [
            "Synthetic chat assistant with a weekly subscription highlighted before annual cost details.",
            "Synthetic AI chat listing advertises a low weekly entry price; total recurring cost is not prominent.",
        ],
        "price_text": "$6.99/week; annual total not prominent (synthetic)",
        "weekly": 6.99,
        "permissions": "notifications;camera",
        "permission_count": 2,
        "sentiment": 0.10,
        "review_count": 48,
        "buzzword": 0.16,
        "trial": "false",
        "auto": "false",
        "pricing_patterns": 2,
        "other_apps": 3,
        "days_since_update": 120,
        "rationale": "Synthetic Group A weekly-price salience example; not a real listing. Pattern concepts: DP01/DP03.",
    },
    "B": {
        "count": 4,
        "label": "risk",
        "category": "writing",
        "texts": [
            "Synthetic writing tool offers a short free trial that renews into a paid recurring plan.",
            "Synthetic assistant trial converts to a weekly paid subscription after the trial period.",
        ],
        "price_text": "3-day free trial, then $4.99/week (synthetic)",
        "weekly": 4.99,
        "permissions": "notifications;photos",
        "permission_count": 2,
        "sentiment": -0.05,
        "review_count": 35,
        "buzzword": 0.12,
        "trial": "true",
        "auto": "true",
        "pricing_patterns": 2,
        "other_apps": 2,
        "days_since_update": 90,
        "rationale": "Synthetic Group B trial-conversion example; not a real listing. Pattern concept: DP02.",
    },
    "C": {
        "count": 3,
        "label": "risk",
        "category": "chat",
        "texts": [
            "Synthetic chatbot interrupts use with repeated paywall and rating prompts.",
            "Synthetic assistant asks for a review and subscription before ordinary use can continue.",
        ],
        "price_text": "Optional subscription prompt (synthetic)",
        "weekly": 2.99,
        "permissions": "notifications",
        "permission_count": 1,
        "sentiment": -0.18,
        "review_count": 22,
        "buzzword": 0.20,
        "trial": "true",
        "auto": "unknown",
        "pricing_patterns": 1,
        "other_apps": 5,
        "days_since_update": 180,
        "rationale": "Synthetic Group C nagging/coerced-action example; not a real listing. Pattern concepts: DP07/DP08.",
    },
    "D": {
        "count": 3,
        "label": "risk",
        "category": "productivity",
        "texts": [
            "Synthetic app describes signup clearly but makes cancellation steps hard to find.",
            "Synthetic service presents a long, unclear cancellation route after a subscription starts.",
        ],
        "price_text": "$9.99/month; cancellation details unclear (synthetic)",
        "weekly": 2.31,
        "permissions": "notifications;calendar",
        "permission_count": 2,
        "sentiment": -0.22,
        "review_count": 18,
        "buzzword": 0.08,
        "trial": "false",
        "auto": "false",
        "pricing_patterns": 2,
        "other_apps": 7,
        "days_since_update": 240,
        "rationale": "Synthetic Group D cancellation-friction example; not a real listing. Pattern concept: DP04.",
    },
    "E": {
        "count": 3,
        "label": "risk",
        "category": "assistant",
        "texts": [
            "Synthetic assistant makes tracking consent prominent while the refusal control is difficult to locate.",
            "Synthetic app requests unrelated permissions and presents privacy choices asymmetrically.",
        ],
        "price_text": "Free with optional subscription (synthetic)",
        "weekly": 1.99,
        "permissions": "contacts;location;camera;microphone;notifications",
        "permission_count": 5,
        "sentiment": 0.02,
        "review_count": 12,
        "buzzword": 0.14,
        "trial": "false",
        "auto": "false",
        "pricing_patterns": 1,
        "other_apps": 4,
        "days_since_update": 300,
        "rationale": "Synthetic Group E privacy-choice/permission example; not a real listing. Pattern concept: DP09; permissions alone are not evidence.",
    },
    "F": {
        "count": 3,
        "label": "risk",
        "category": "image",
        "texts": [
            "Synthetic image tool repeats a countdown and unverifiable popularity claims near the purchase button.",
            "Synthetic AI listing uses an unverified limited-time banner and prominent upgrade control.",
        ],
        "price_text": "Limited-time offer; $5.49/week (synthetic)",
        "weekly": 5.49,
        "permissions": "photos;notifications",
        "permission_count": 2,
        "sentiment": -0.08,
        "review_count": 60,
        "buzzword": 0.28,
        "trial": "true",
        "auto": "true",
        "pricing_patterns": 2,
        "other_apps": 1,
        "days_since_update": 45,
        "rationale": "Synthetic Group F urgency/social-proof/interface example; not a real listing. Pattern concepts: DP05/DP06/DP10.",
    },
    "G": {
        "count": 25,
        "label": "non_risk",
        "category": "productivity",
        "texts": [
            "Synthetic productivity assistant lists features and recurring price clearly, with a visible skip option.",
            "Synthetic AI tool provides a free tier and plainly describes optional paid features and billing cadence.",
            "Synthetic writing helper shows trial length, renewal date, full recurring price, and cancellation instructions before signup.",
        ],
        "price_text": "$9.99/month; optional plan and cancellation details shown (synthetic)",
        "weekly": 2.31,
        "permissions": "notifications",
        "permission_count": 1,
        "sentiment": 0.42,
        "review_count": 140,
        "buzzword": 0.04,
        "trial": "false",
        "auto": "false",
        "pricing_patterns": 0,
        "other_apps": 12,
        "days_since_update": 35,
        "rationale": "Synthetic Group G transparent/low-pressure example; not a real listing or proof of safety.",
    },
    "H": {
        "count": 15,
        "label": "unknown",
        "category": "unknown",
        "texts": [
            "Synthetic listing has too little information to assess price, trial, permissions, or cancellation terms.",
            "Synthetic record contains conflicting or missing signals; no risk conclusion is supported.",
            "Synthetic app description is available, but price and update information are not provided.",
        ],
        "price_text": "",
        "weekly": None,
        "permissions": "",
        "permission_count": None,
        "sentiment": None,
        "review_count": None,
        "buzzword": None,
        "trial": "",
        "auto": "",
        "pricing_patterns": None,
        "other_apps": None,
        "days_since_update": None,
        "rationale": "Synthetic Group H insufficient/conflicting-evidence example; unknown is not a negative class.",
    },
}


def _number(value: object) -> str:
    if value is None or value == "":
        return ""
    if isinstance(value, float):
        return f"{value:.4f}".rstrip("0").rstrip(".")
    return str(value)


def build_rows() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for group_id, spec in GROUPS.items():
        for i in range(1, int(spec["count"]) + 1):
            text = spec["texts"][(i - 1) % len(spec["texts"])]
            # Deterministic, small perturbations keep rows distinct without
            # suggesting observed variation in any real product.
            sentiment = spec["sentiment"]
            if sentiment is not None:
                sentiment = max(-1.0, min(1.0, sentiment + ((i % 3) - 1) * 0.04))
            weekly = spec["weekly"]
            if weekly is not None:
                weekly = round(weekly + ((i % 3) - 1) * 0.25, 2)
            review_count = spec["review_count"]
            if review_count is not None:
                review_count = int(review_count) + i * 3
            buzzword = spec["buzzword"]
            if buzzword is not None:
                buzzword = round(max(0.0, min(1.0, buzzword + ((i % 4) - 1) * 0.01)), 4)
            other_apps = spec["other_apps"]
            if other_apps is not None:
                other_apps = int(other_apps) + (i % 4)
            days = spec["days_since_update"]
            if days is not None:
                days = int(days) + (i % 5) * 7
            weekly_text = _number(weekly)
            price_text = str(spec["price_text"])
            if group_id == "H":
                price_text = ""
            elif group_id in {"A", "B", "C", "D", "E", "F"} and weekly_text:
                price_text = price_text.replace("$6.99", f"${weekly_text}").replace("$4.99", f"${weekly_text}").replace("$2.99", f"${weekly_text}").replace("$5.49", f"${weekly_text}")
            row = {
                "record_id": f"SYN-{group_id}-{i:03d}",
                "profile_group": group_id,
                "app_name": f"Synthetic AI App {group_id}-{i:03d}",
                "platform": "Synthetic",
                "category": str(spec["category"]),
                "origin_type": "synthetic",
                "source_url": f"synthetic://ai-compass/fixture/group-{group_id.lower()}",
                "source_checked_at": GENERATED_AT,
                "listing_text": text,
                "price_text": price_text,
                "price_per_week_usd": _number(weekly),
                "permission_list": str(spec["permissions"]),
                "permission_count": _number(spec["permission_count"]),
                "review_sentiment": _number(sentiment),
                "review_count": _number(review_count),
                "buzzword_density": _number(buzzword),
                "free_trial_flag": str(spec["trial"]),
                "auto_convert_flag": str(spec["auto"]),
                "pricing_pattern_count": _number(spec["pricing_patterns"]),
                "description_length": str(len(text)),
                "developer_other_apps_count": _number(other_apps),
                "days_since_last_update": _number(days),
                "label": str(spec["label"]),
                "label_rationale": str(spec["rationale"]),
            }
            rows.append(row)
    return rows


def main() -> None:
    rows = build_rows()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="raise")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic rows with {len(COLUMNS)} columns: {OUTPUT}")


if __name__ == "__main__":
    main()
