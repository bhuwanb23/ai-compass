"""Evidence-aware feature extraction for the 14-column AI Compass model.

Raw evidence and provenance live in a separate JSON observation file. This
module writes the compact model CSV requested by the Phase 3 contract while
leaving unsupported values blank rather than silently defaulting them to zero.
The Rust heuristics are descriptive features, not probabilities or verdicts.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Mapping

import compass_core

FEATURE_COLUMNS = (
    "price_per_week_usd",
    "has_free_trial",
    "auto_converts_trial",
    "free_tier_exists",
    "wraps_free_tool",
    "permission_count",
    "unexpected_permission_count",
    "review_sentiment_score",
    "buzzword_density",
    "description_length_chars",
    "developer_other_app_count",
    "days_since_last_update",
    "pricing_dark_pattern_count",
    "claims_beats_competitor",
)
CSV_COLUMNS = ("app_name", *FEATURE_COLUMNS, "label")

# Keep this explicit and high precision; general praise or "#1" language is
# not enough to assert that a product claims to beat a named competitor.
_COMPETITOR_CLAIMS = (
    "beats gpt",
    "beats chatgpt",
    "better than chatgpt",
    "better than claude",
    "surpasses claude",
    "surpasses chatgpt",
    "outperforms chatgpt",
    "outperforms claude",
)


def extract_record(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return one model row plus Rust review signals from a curated observation.

    A missing text field remains missing. An explicitly captured empty
    description gets a neutral Rust buzzword score of 0.5 and length 0.
    Manually sourced features must be under ``features`` and should have
    field-level evidence in the observation's provenance sidecar.
    """
    supplied = record.get("features") or {}
    row: dict[str, Any] = {name: supplied.get(name) for name in FEATURE_COLUMNS}
    listing_text = record.get("listing_text")
    listing_text_complete = record.get("listing_text_complete") is True
    pricing_text = record.get("pricing_text")
    pricing_signals: list[str] | None = None

    if listing_text is not None:
        if not isinstance(listing_text, str):
            raise TypeError(f"listing_text must be str or null for {record.get('record_id')}")
        if listing_text_complete:
            row["buzzword_density"] = float(compass_core.score_buzzword_density(listing_text))
            row["description_length_chars"] = len(listing_text)
            normalized = " ".join(listing_text.casefold().split())
            row["claims_beats_competitor"] = int(
                any(phrase in normalized for phrase in _COMPETITOR_CLAIMS)
            )

    pricing_text_complete = record.get("pricing_text_complete") is True
    if pricing_text is not None:
        if not isinstance(pricing_text, str):
            raise TypeError(f"pricing_text must be str or null for {record.get('record_id')}")
        pricing_signals = list(compass_core.detect_pricing_dark_patterns(pricing_text))
        # Always preserve the raw Rust review prompts in the scores sidecar.
        # Only place their count in the model matrix when the captured pricing
        # excerpt is complete enough to compare consistently across records.
        if pricing_text_complete:
            row["pricing_dark_pattern_count"] = len(pricing_signals)

    label = record.get("label", "unknown")
    if label not in (0, 1, "0", "1", "unknown"):
        raise ValueError(f"Unsupported label {label!r} for {record.get('record_id')}")

    return {
        "record_id": record.get("record_id"),
        "app_name": record["app_name"],
        "label": str(label),
        "features": row,
        "listing_text_complete": listing_text_complete,
        "pricing_text_complete": pricing_text_complete,
        "pricing_pattern_signals": pricing_signals,
    }


def build_files(input_path: Path, csv_path: Path, scores_path: Path) -> list[dict[str, Any]]:
    """Build a fixed-order 16-column CSV and a provenance-preserving score JSON."""
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    records = payload.get("records")
    if not isinstance(records, list):
        raise ValueError("Observation JSON must contain a records list")

    extracted = [extract_record(record) for record in records]
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS, extrasaction="raise")
        writer.writeheader()
        for item in extracted:
            row = {"app_name": item["app_name"], "label": item["label"]}
            row.update(item["features"])
            writer.writerow(row)

    scores_path.parent.mkdir(parents=True, exist_ok=True)
    scores_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "source_observations": str(input_path),
                "feature_columns": list(FEATURE_COLUMNS),
                "records": extracted,
                "training_status": "not_ready_until_two_evidenced_classes_and_missingness_review",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return extracted


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).parent / "data" / "phase1_observations.json",
    )
    parser.add_argument(
        "--csv-output",
        type=Path,
        default=Path(__file__).parent / "data" / "ai_compass_training_seed.csv",
    )
    parser.add_argument(
        "--scores-output",
        type=Path,
        default=Path(__file__).parent / "data" / "phase1_extracted_scores.json",
    )
    args = parser.parse_args()
    extracted = build_files(args.input, args.csv_output, args.scores_output)
    print(f"Wrote {len(extracted)} evidence observations to {args.csv_output}")
    print(f"Saved Rust scores and signals to {args.scores_output}")
    labels = {}
    for item in extracted:
        labels[item["label"]] = labels.get(item["label"], 0) + 1
    print("Labels:", labels)
    print("Rows with a known binary label:", sum(item["label"] in {"0", "1"} for item in extracted))


if __name__ == "__main__":
    main()
