"""Gate-checked classifier training entry point.

The gate runs first, using only the standard library: the seed CSV must
contain at least 12 complete rows (every canonical feature present) per
binary class, including a real negative class. The synthetic smoke fixture
is refused by filename and is never training data. While the gate blocks,
this script prints a gate report and exits nonzero without touching sklearn
or writing any model artifact.

Run from the repository root:
    backend/.venv/Scripts/python.exe backend/train/train_classifier.py
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

TRAIN_DIR = Path(__file__).resolve().parent
BACKEND_ROOT = TRAIN_DIR.parent
DATA_DIR = TRAIN_DIR / "data"

MIN_ROWS_PER_CLASS = 12
FORBIDDEN_FILENAMES = {"ai_compass_smoke_test.csv"}

# Mirrors feature_extractor.CSV_COLUMNS (kept local so the gate can run
# before the compass_core-dependent extractor is imported).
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


def gate_counts(csv_path: Path) -> Counter:
    """Count complete, binary-labeled rows per class in the seed CSV."""
    counts: Counter = Counter()
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != CSV_COLUMNS:
            raise ValueError(
                f"CSV header differs from canonical 16-column order: {reader.fieldnames}"
            )
        for row in reader:
            label = (row.get("label") or "").strip()
            if label not in {"0", "1"}:
                continue
            if any(not (row.get(name) or "").strip() for name in FEATURE_COLUMNS):
                continue
            counts[label] += 1
    return counts


def train(csv_path: Path, model_output: Path) -> int:
    """Train only after the gate passes; lazily import heavy dependencies."""
    import joblib
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    rows = []
    labels = []
    with csv_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            rows.append([float(row[name]) for name in FEATURE_COLUMNS])
            labels.append(int(row["label"]))

    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )
    model.fit(rows, labels)
    model_output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_output)
    print(f"Trained on {len(rows)} complete rows; wrote {model_output}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--csv",
        type=Path,
        default=DATA_DIR / "ai_compass_training_seed.csv",
    )
    parser.add_argument(
        "--model-output",
        type=Path,
        default=BACKEND_ROOT / "app" / "ml" / "models" / "classifier.joblib",
    )
    args = parser.parse_args(argv)

    if args.csv.name in FORBIDDEN_FILENAMES:
        print(
            "REFUSED: the synthetic smoke fixture is not training data and "
            "must never be used to train the classifier."
        )
        return 2
    if not args.csv.is_file():
        print(f"REFUSED: training seed not found: {args.csv}")
        return 2

    counts = gate_counts(args.csv)
    print(f"Complete binary-labeled rows per class: {dict(sorted(counts.items()))}")
    print(f"Gate: >={MIN_ROWS_PER_CLASS} complete rows per class (including negatives)")
    blocked = [
        label for label in ("0", "1") if counts.get(label, 0) < MIN_ROWS_PER_CLASS
    ]
    if blocked:
        print(f"BLOCKED: insufficient complete rows for class(es) {blocked}; not training.")
        print("No model artifact was written. Do not fabricate rows to pass the gate.")
        return 1

    return train(args.csv, args.model_output)


if __name__ == "__main__":
    sys.exit(main())
