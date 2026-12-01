import json
from pathlib import Path

import pytest

from backend.train.feature_extractor import FEATURE_COLUMNS
from backend.train.validate_training_seed import calendar_day_age, valid_observed_at


@pytest.mark.parametrize(
    ("value", "precision", "expected"),
    [
        ("2025-11", "month", True),
        ("2025-02", "month", True),
        ("2025-11-19", "day", True),
        ("2025-11-19", None, True),
        ("2025-11", None, False),
        ("2025-11", "day", False),
        ("2025-11-19", "month", False),
        ("2025-13", "month", False),
        ("2025-00", "month", False),
        ("2025-11-31", "day", False),
        ("2025-2", "month", False),
        (None, "month", False),
    ],
)
def test_observation_date_precision_is_explicit_and_valid(value, precision, expected):
    assert valid_observed_at(value, precision) is expected


@pytest.mark.parametrize(
    ("source_date", "update_date", "expected"),
    [
        ("2026-12-01", "2026-12-01", 0),
        ("2026-12-01", "2026-11-30", 1),
        ("2026-12-01", "2026-11-24", 7),
        ("2026-12-01", "2026-06-19", 165),
    ],
)
def test_calendar_day_age_uses_exact_iso_dates(source_date, update_date, expected):
    assert calendar_day_age(source_date, update_date) == expected


def test_calendar_day_age_rejects_relative_or_future_dates():
    with pytest.raises(ValueError):
        calendar_day_age("2026-12-01", "6d ago")
    with pytest.raises(ValueError):
        calendar_day_age("2026-12-01", "2026-12-02")


def test_historical_sophos_ios_proxy_fields_are_not_model_features():
    path = Path(__file__).resolve().parents[1] / "train" / "data" / "phase1_observations.json"
    records = json.loads(path.read_text(encoding="utf-8"))["records"]
    sophos_ios = [
        record
        for record in records
        if record["record_id"].startswith("sophos-2023-") and record["platform"] == "iOS"
    ]
    assert len(sophos_ios) == 4
    for record in sophos_ios:
        for feature in ("permission_count", "review_sentiment_score", "developer_other_app_count"):
            assert feature in FEATURE_COLUMNS
            assert record["features"][feature] is None
            assert record["feature_provenance"][feature]["value"] is None
            assert record["feature_provenance"][feature]["tier"] == "unavailable"
