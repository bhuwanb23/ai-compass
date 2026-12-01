import csv
import json

import pytest

from backend.train.feature_extractor import CSV_COLUMNS, FEATURE_COLUMNS, build_files, extract_record


def _record(**overrides):
    record = {
        "record_id": "test-record",
        "app_name": "Sample AI App",
        "label": "unknown",
        "listing_text": None,
        "listing_text_complete": False,
        "pricing_text": None,
        "pricing_text_complete": False,
        "features": {},
    }
    record.update(overrides)
    return record


def test_canonical_feature_contract_has_fourteen_features_and_sixteen_csv_columns():
    assert len(FEATURE_COLUMNS) == 14
    assert CSV_COLUMNS == ("app_name", *FEATURE_COLUMNS, "label")
    assert len(CSV_COLUMNS) == 16


def test_extractor_preserves_label_source_group_without_adding_it_to_training_features():
    row = extract_record(
        _record(label=1, label_source_group_id="study-source-group")
    )
    assert row["label_source_group_id"] == "study-source-group"
    assert set(row["features"]) == set(FEATURE_COLUMNS)


def test_missing_description_stays_missing_but_observed_empty_description_is_neutral():
    missing = extract_record(_record())
    assert missing["features"]["buzzword_density"] is None
    assert missing["features"]["description_length_chars"] is None

    empty = extract_record(_record(listing_text="", listing_text_complete=True))
    assert empty["features"]["buzzword_density"] == 0.5
    assert empty["features"]["description_length_chars"] == 0


def test_incomplete_description_does_not_enter_model_features():
    row = extract_record(
        _record(listing_text="A partial revolutionary AI listing excerpt", listing_text_complete=False)
    )
    assert row["features"]["buzzword_density"] is None
    assert row["features"]["description_length_chars"] is None
    assert row["features"]["claims_beats_competitor"] is None


def test_complete_description_and_pricing_text_use_compass_core():
    row = extract_record(
        _record(
            listing_text="A revolutionary tool that beats GPT-4 with reproducible evaluation.",
            listing_text_complete=True,
            pricing_text="Weekly ($6.99), monthly ($9.99), yearly ($49.99). After the free trial, payment is charged; subscriptions auto-renew.",
            pricing_text_complete=True,
        )
    )
    assert 0.0 <= row["features"]["buzzword_density"] <= 1.0
    assert row["features"]["description_length_chars"] == len(
        "A revolutionary tool that beats GPT-4 with reproducible evaluation."
    )
    assert row["features"]["claims_beats_competitor"] == 1
    assert row["features"]["pricing_dark_pattern_count"] >= 1
    assert any(
        signal.startswith("Trial/renewal wording")
        for signal in row["pricing_pattern_signals"]
    )


def test_incomplete_pricing_excerpt_keeps_rust_diagnostics_but_not_feature_count():
    row = extract_record(
        _record(
            pricing_text="A $7 a week offer after a free trial.",
            pricing_text_complete=False,
        )
    )
    assert row["features"]["pricing_dark_pattern_count"] is None
    assert any(
        signal.startswith("Weekly billing interval")
        for signal in row["pricing_pattern_signals"]
    )


def test_unknown_records_are_excluded_from_training_csv_but_scores_are_saved(tmp_path):
    observations = tmp_path / "observations.json"
    csv_path = tmp_path / "training.csv"
    scores_path = tmp_path / "scores.json"
    observations.write_text(
        json.dumps({"records": [_record(listing_text="", listing_text_complete=True)]}),
        encoding="utf-8",
    )

    build_files(observations, csv_path, scores_path)

    with csv_path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        assert tuple(reader.fieldnames) == CSV_COLUMNS
        assert list(reader) == []
    scores = json.loads(scores_path.read_text(encoding="utf-8"))
    assert scores["records"][0]["features"]["permission_count"] is None
    assert scores["records"][0]["training_eligible"] is False
    assert scores["training_status"]["complete_binary_row_count"] == 0


def test_binary_labeled_row_with_any_missing_feature_is_excluded_from_training_csv(tmp_path):
    observations = tmp_path / "observations.json"
    csv_path = tmp_path / "training.csv"
    scores_path = tmp_path / "scores.json"
    observations.write_text(
        json.dumps({"records": [_record(label=1, listing_text="", listing_text_complete=True)]}),
        encoding="utf-8",
    )

    build_files(observations, csv_path, scores_path)

    with csv_path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        assert tuple(reader.fieldnames) == CSV_COLUMNS
        assert list(reader) == []
    scores = json.loads(scores_path.read_text(encoding="utf-8"))
    assert scores["records"][0]["label"] == "1"
    assert scores["records"][0]["training_eligible"] is False
    assert any(item.startswith("missing features:") for item in scores["records"][0]["training_blockers"])


def test_complete_binary_labeled_row_is_written_with_no_blank_features(tmp_path):
    observations = tmp_path / "observations.json"
    csv_path = tmp_path / "training.csv"
    scores_path = tmp_path / "scores.json"
    features = {name: 0 for name in FEATURE_COLUMNS}
    features.update({"review_sentiment_score": 0.0, "buzzword_density": 0.5})
    observations.write_text(
        json.dumps(
            {
                "records": [
                    _record(
                        label=1,
                        listing_text="plain description",
                        listing_text_complete=True,
                        pricing_text="",
                        pricing_text_complete=True,
                        features=features,
                    )
                ]
            }
        ),
        encoding="utf-8",
    )

    build_files(observations, csv_path, scores_path)

    with csv_path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        assert tuple(reader.fieldnames) == CSV_COLUMNS
    assert len(rows) == 1
    assert rows[0]["label"] == "1"
    assert all(rows[0][name] != "" for name in FEATURE_COLUMNS)


def test_invalid_labels_are_rejected():
    with pytest.raises(ValueError):
        extract_record(_record(label="maybe"))
