"""Validate the evidence-backed 14-feature seed and generated score/CSV files.

This checks provenance (including date precision and label source groups) and
file consistency; it does not decide labels, certify products, or make a dataset
eligible for model training.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

TRAIN_DIR = Path(__file__).resolve().parent
ROOT = TRAIN_DIR.parents[1]
sys.path.insert(0, str(TRAIN_DIR))

from feature_extractor import CSV_COLUMNS, FEATURE_COLUMNS, extract_record  # noqa: E402

DATA_DIR = TRAIN_DIR / "data"
OBSERVATIONS_PATH = DATA_DIR / "phase1_observations.json"
CSV_PATH = DATA_DIR / "ai_compass_training_seed.csv"
SCORES_PATH = DATA_DIR / "phase1_extracted_scores.json"
RISK_LEADS_PATH = DATA_DIR / "phase1_risk_leads.json"

BINARY_FEATURES = {
    "has_free_trial",
    "auto_converts_trial",
    "free_tier_exists",
    "wraps_free_tool",
    "claims_beats_competitor",
}
COUNT_FEATURES = {
    "permission_count",
    "unexpected_permission_count",
    "description_length_chars",
    "developer_other_app_count",
    "days_since_last_update",
    "pricing_dark_pattern_count",
}
FLOAT_RANGES = {
    "review_sentiment_score": (-1.0, 1.0),
    "buzzword_density": (0.0, 1.0),
}
ALLOWED_ORIGINS = {"historical_report", "observed_listing"}
ALLOWED_LABELS = {0, 1, "0", "1", "unknown"}


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"could not read {path.relative_to(ROOT)}: {exc}")
    if not isinstance(value, dict):
        fail(f"{path.relative_to(ROOT)} must contain a JSON object")
    return value


def valid_date(value: Any) -> bool:
    """Accept an exact ISO calendar date for source-check timestamps."""
    if not isinstance(value, str):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def valid_observed_at(value: Any, precision: Any = None) -> bool:
    """Accept exact dates or truthful month-precision observation dates."""
    if not isinstance(value, str):
        return False
    if len(value) == 7 and value[4:5] == "-":
        if precision != "month":
            return False
        try:
            date.fromisoformat(value + "-01")
            return True
        except ValueError:
            return False
    if precision not in (None, "day"):
        return False
    return valid_date(value)


def calendar_day_age(source_date: Any, update_date: Any) -> int:
    """Return calendar days from a dated source check to an exact update date."""
    if not valid_date(source_date) or not valid_date(update_date):
        raise ValueError("source and update dates must be exact ISO calendar dates")
    age = (date.fromisoformat(source_date) - date.fromisoformat(update_date)).days
    if age < 0:
        raise ValueError("update date cannot be after the source-check date")
    return age


def same_feature(actual: Any, expected: Any, record_id: str, feature: str) -> None:
    if expected is None:
        if actual != "":
            fail(f"{record_id}.{feature}: expected blank for null, got {actual!r}")
        return
    try:
        observed = float(actual)
        wanted = float(expected)
    except (TypeError, ValueError):
        fail(f"{record_id}.{feature}: expected numeric {expected!r}, got {actual!r}")
    if not math.isclose(observed, wanted, rel_tol=1e-12, abs_tol=1e-12):
        fail(f"{record_id}.{feature}: CSV {observed!r} differs from score {wanted!r}")


def main() -> None:
    for path in (OBSERVATIONS_PATH, CSV_PATH, SCORES_PATH, RISK_LEADS_PATH):
        if not path.is_file():
            fail(f"missing {path.relative_to(ROOT)}")

    observations = read_json(OBSERVATIONS_PATH)
    records = observations.get("records")
    if observations.get("schema_version") != 1 or not isinstance(records, list):
        fail("observation JSON must be schema_version 1 with a records list")
    if observations.get("dataset_kind") != "partial evidence-backed observations; not a trainable corpus":
        fail("dataset_kind must continue to mark this seed as not trainable")

    ids: list[str] = []
    for record in records:
        record_id = record.get("record_id")
        if not isinstance(record_id, str) or not record_id:
            fail("every observation needs a non-empty record_id")
        ids.append(record_id)
        if record.get("origin_type") not in ALLOWED_ORIGINS:
            fail(f"{record_id}: invalid origin_type {record.get('origin_type')!r}")
        if record.get("label") not in ALLOWED_LABELS:
            fail(f"{record_id}: invalid label {record.get('label')!r}")
        if not valid_observed_at(
            record.get("observed_at"), record.get("observed_at_precision")
        ):
            fail(
                f"{record_id}: observed_at must be an ISO date or YYYY-MM with observed_at_precision='month'"
            )
        if not valid_date(record.get("source_checked_at")):
            fail(f"{record_id}: source_checked_at must be an ISO date")
        if str(record.get("label")) in {"0", "1"}:
            group_id = record.get("label_source_group_id")
            if not isinstance(group_id, str) or not group_id.strip():
                fail(f"{record_id}: binary labels require a non-empty label_source_group_id")
        if not record.get("source_url", "").startswith("https://"):
            fail(f"{record_id}: primary source_url must be HTTPS")
        evidence = record.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            fail(f"{record_id}: source evidence list is missing")
        if any(not item.get("source_url", "").startswith("https://") for item in evidence):
            fail(f"{record_id}: each evidence item needs an HTTPS source_url")

        features = record.get("features")
        if not isinstance(features, dict) or set(features) != set(FEATURE_COLUMNS):
            fail(f"{record_id}: features must contain exactly the 14 canonical columns")
        for name, value in features.items():
            if value is None:
                continue
            if name in BINARY_FEATURES and value not in (0, 1):
                fail(f"{record_id}.{name}: expected 0, 1, or null")
            if name == "price_per_week_usd":
                if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
                    fail(f"{record_id}.{name}: expected non-negative numeric USD or null")
            if name in COUNT_FEATURES:
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    fail(f"{record_id}.{name}: expected non-negative integer or null")
            if name in FLOAT_RANGES:
                low, high = FLOAT_RANGES[name]
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
                    fail(f"{record_id}.{name}: expected numeric value in [{low}, {high}] or null")

        provenance = record.get("feature_provenance")
        if provenance is not None:
            if not isinstance(provenance, dict):
                fail(f"{record_id}: feature_provenance must be an object when present")
            for name, entry in provenance.items():
                if name not in FEATURE_COLUMNS or not isinstance(entry, dict):
                    fail(f"{record_id}: invalid feature_provenance entry for {name!r}")
                if entry.get("value") != features[name]:
                    fail(f"{record_id}.{name}: provenance value differs from the feature value")
                if entry.get("tier") == "unavailable" and features[name] is not None:
                    fail(f"{record_id}.{name}: unavailable provenance cannot support a non-null feature")

        listing_metadata = record.get("listing_snapshot_metadata")
        if listing_metadata is not None and not isinstance(listing_metadata, dict):
            fail(f"{record_id}: listing_snapshot_metadata must be an object")
        if isinstance(listing_metadata, dict) and listing_metadata.get("latest_update_iso_date") is not None:
            try:
                expected_age = calendar_day_age(
                    record["source_checked_at"], listing_metadata["latest_update_iso_date"]
                )
            except ValueError as exc:
                fail(f"{record_id}: invalid App Store update-date metadata: {exc}")
            if features["days_since_last_update"] != expected_age:
                fail(
                    f"{record_id}.days_since_last_update: expected {expected_age} from exact update date, "
                    f"got {features['days_since_last_update']!r}"
                )

        if record.get("listing_text_complete") is True and not isinstance(record.get("listing_text"), str):
            fail(f"{record_id}: complete listing text is missing")
        if record.get("pricing_text_complete") is True and not isinstance(record.get("pricing_text"), str):
            fail(f"{record_id}: complete pricing text is missing")
        assessment = record.get("assessment", {})
        if assessment.get("training_eligible") is True and record.get("label") not in (0, 1, "0", "1"):
            fail(f"{record_id}: an unknown-label row cannot be training eligible")

    if len(ids) != len(set(ids)):
        fail("record_id values must be unique")

    scores = read_json(SCORES_PATH)
    score_records = scores.get("records")
    if not isinstance(score_records, list) or [r.get("record_id") for r in score_records] != ids:
        fail("extracted score rows must match observation IDs and order")
    if scores.get("feature_columns") != list(FEATURE_COLUMNS):
        fail("scores sidecar feature order differs from the canonical contract")

    recomputed_rows = [extract_record(record) for record in records]
    for score, recomputed in zip(score_records, recomputed_rows, strict=True):
        record_id = recomputed["record_id"]
        if score != recomputed:
            fail(f"{record_id}: extracted-score sidecar is stale relative to observations/Rust extractor")

    eligible = [item for item in recomputed_rows if item["training_eligible"]]
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(CSV_COLUMNS):
            fail(f"CSV header differs from canonical 16-column order: {reader.fieldnames}")
        csv_rows = list(reader)
    if len(csv_rows) != len(eligible):
        fail(f"CSV has {len(csv_rows)} rows but only {len(eligible)} complete binary-labeled observations are eligible")

    for score, row in zip(eligible, csv_rows, strict=True):
        record_id = score["record_id"]
        if score["label"] not in {"0", "1"} or not score["training_eligible"]:
            fail(f"{record_id}: unknown/incomplete row leaked into the training CSV")
        if row["app_name"] != score["app_name"] or row["label"] != score["label"]:
            fail(f"{record_id}: CSV app name/label differs from the eligible score row")
        for feature in FEATURE_COLUMNS:
            if score["features"][feature] is None:
                fail(f"{record_id}.{feature}: eligible training rows must have no null features")
            same_feature(row[feature], score["features"][feature], record_id, feature)

    status = scores.get("training_status", {})
    if status.get("complete_binary_row_count") != len(eligible):
        fail("scores training_status has an incorrect complete_binary_row_count")
    if status.get("unknown_and_incomplete_rows_excluded_from_csv") is not True:
        fail("scores sidecar must explicitly mark unknown/incomplete rows as excluded")

    leads = read_json(RISK_LEADS_PATH).get("leads")
    if not isinstance(leads, list):
        fail("risk-leads sidecar must contain a leads list")
    if any(lead.get("label_for_training") is not None for lead in leads):
        fail("adjacent/cross-domain risk leads must not be silently given classifier labels")

    observation_label_counts = Counter(str(record["label"]) for record in records)
    training_label_counts = Counter(item["label"] for item in eligible)
    binary_label_group_counts = Counter(
        str(record["label_source_group_id"])
        for record in records
        if str(record["label"]) in {"0", "1"}
    )
    print(f"PASS: {len(records)} unique observations; full 14-feature score sidecar matches the source data.")
    print(f"Observation labels: {dict(observation_label_counts)}")
    print(f"Binary-label source-group counts: {dict(sorted(binary_label_group_counts.items()))}")
    print(f"PASS: training CSV contains {len(eligible)} complete binary-labeled rows, no unknown rows, and no blank features.")
    print(f"Training label counts: {dict(training_label_counts)}")
    print(f"PASS: {len(leads)} adjacent/cross-domain leads remain separate and unlabeled for training.")
    if any(training_label_counts.get(label, 0) < 12 for label in ("0", "1")):
        print("BLOCKED: minimum 12 complete rows per binary class is not met; do not train or report model metrics.")
    else:
        print("NOTE: count threshold met; independent evidence grouping and leakage review are still required before training.")


if __name__ == "__main__":
    main()
