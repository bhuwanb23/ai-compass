"""Consistency checks for Phase 1 trust/privacy data and the synthetic CSV fixture."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from build_phase1_fixture import COLUMNS


ROOT = Path(__file__).resolve().parents[2]
TRUST_PATH = ROOT / "backend" / "app" / "data" / "trust_db.json"
PRIVACY_PATH = ROOT / "backend" / "app" / "data" / "privacy_db.json"
CSV_PATH = ROOT / "backend" / "train" / "data" / "ai_compass_smoke_test.csv"
EXPECTED_LABELS = {"risk": 20, "non_risk": 25, "unknown": 15}
EXPECTED_GROUPS = {"A": 4, "B": 4, "C": 3, "D": 3, "E": 3, "F": 3, "G": 25, "H": 15}


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # include JSON/path errors in a useful message
        fail(f"could not read {path.relative_to(ROOT)}: {exc}")


def main() -> None:
    for path in (TRUST_PATH, PRIVACY_PATH, CSV_PATH):
        if not path.is_file():
            fail(f"missing {path.relative_to(ROOT)}")

    trust = read_json(TRUST_PATH)
    privacy = read_json(PRIVACY_PATH)
    tax = trust.get("dark_pattern_taxonomy", [])
    tax_ids = [item.get("id") for item in tax]
    if len(tax) != 11 or len(set(tax_ids)) != 11:
        fail(f"taxonomy must have exactly 11 unique IDs; found {len(tax)} records")
    if set(tax_ids) != {f"DP{i:02d}" for i in range(1, 12)}:
        fail("taxonomy IDs must be DP01 through DP11")

    known_scams = trust.get("known_scams", [])
    if not known_scams:
        fail("expected source-backed historical examples in known_scams")
    for record in known_scams:
        if not record.get("record_id") or not record.get("app_name"):
            fail("every historical record needs a record_id and app_name")
        if record.get("current_status") != "unknown":
            fail(f"historical record {record.get('record_id')} must not imply current status")
        if not record.get("evidence") or not all(e.get("source_url") for e in record["evidence"]):
            fail(f"historical record {record.get('record_id')} is missing source URLs")
        if not record.get("pattern_ids") or not set(record["pattern_ids"]).issubset(tax_ids):
            fail(f"historical record {record.get('record_id')} references an unknown taxonomy ID")

    legit = trust.get("known_legit", [])
    if len(legit) != 25:
        fail(f"expected 25 official product identity records, found {len(legit)}")
    if any(item.get("risk_status") != "not_assessed" for item in legit):
        fail("known_legit records must not imply a safety/risk assessment")
    identity_notes = trust.get("identity_notes", [])
    if not any(note.get("query") == "ChatGenie Pro" and note.get("status") == "unresolved" for note in identity_notes):
        fail("unresolved ChatGenie Pro identity note is missing")
    genie = next((item for item in known_scams if item.get("record_id") == "sophos-2023-genie-appnation-ios"), None)
    if not genie or "ChatGenie Pro" in genie.get("aliases", []):
        fail("ChatGenie Pro must not be aliased to AppNation Genie")

    profiles = privacy.get("profiles", [])
    if len(profiles) != 25:
        fail(f"expected 25 privacy profiles, found {len(profiles)}")
    allowed_training = {"no", "no_by_default", "yes", "yes_by_default", "conditional", "unknown"}
    for profile in profiles:
        if not profile.get("source_url") or not profile.get("checked_at"):
            fail(f"privacy profile {profile.get('product_id')} is missing source/date")
        status = profile.get("training_use", {}).get("status")
        if status not in allowed_training:
            fail(f"privacy profile {profile.get('product_id')} has invalid training status {status!r}")
        for field in ("retention", "third_party_processing"):
            if not profile.get(field, {}).get("summary"):
                fail(f"privacy profile {profile.get('product_id')} is missing {field} scope/unknown note")

    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            fail(f"CSV header differs from the 24-column spec: got {reader.fieldnames}")
        rows = list(reader)
    if len(rows) != 60:
        fail(f"expected 60 fixture rows, found {len(rows)}")
    if any(row.get("origin_type") != "synthetic" for row in rows):
        fail("all smoke-test rows must be explicitly marked synthetic")
    if any(not row.get("app_name", "").startswith("Synthetic AI App ") for row in rows):
        fail("fixture contains an app name that does not use the synthetic prefix")
    if any(not row.get("source_url", "").startswith("synthetic://") for row in rows):
        fail("fixture rows must use synthetic:// provenance, not real app URLs")
    if any(row.get("source_checked_at") != "2026-12-01" for row in rows):
        fail("fixture generation date must be explicit")

    label_counts = Counter(row["label"] for row in rows)
    if dict(label_counts) != EXPECTED_LABELS:
        fail(f"label distribution mismatch: {dict(label_counts)}")
    group_counts = Counter(row["profile_group"] for row in rows)
    if dict(group_counts) != EXPECTED_GROUPS:
        fail(f"group distribution mismatch: {dict(group_counts)}")

    for row in rows:
        sentiment = row["review_sentiment"]
        if sentiment:
            value = float(sentiment)
            if not -1.0 <= value <= 1.0:
                fail(f"review_sentiment out of range in {row['record_id']}")
        density = row["buzzword_density"]
        if density:
            value = float(density)
            if not 0.0 <= value <= 1.0:
                fail(f"buzzword_density out of range in {row['record_id']}")
        if row["auto_convert_flag"] not in {"", "true", "false", "unknown"}:
            fail(f"invalid auto_convert_flag in {row['record_id']}")
        if row["free_trial_flag"] not in {"", "true", "false", "unknown"}:
            fail(f"invalid free_trial_flag in {row['record_id']}")

    print(f"PASS: trust_db.json parses; {len(known_scams)} historical source-backed examples remain current-status unknown.")
    print(f"PASS: trust_db.json contains 25 product identities (risk not assessed) and {len(tax)} unique taxonomy IDs.")
    print("PASS: privacy_db.json parses; all 25 records carry source/date and explicit retention/provider scope.")
    print("PASS: CSV has exactly 24 columns and 60 synthetic smoke-test rows (20 risk / 25 non_risk / 15 unknown).")
    print("NOTICE: This fixture is synthetic only. Do not train or report classifier metrics from it.")


if __name__ == "__main__":
    main()
