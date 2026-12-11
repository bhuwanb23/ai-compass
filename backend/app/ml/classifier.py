"""Gate-checked fleeceware classifier loader.

No model artifact exists yet: Phase 3 training is blocked until the training
seed contains at least 12 complete, binary-labeled rows per class (including
a real negative class), reviewed for evidence-group leakage. This module
therefore honestly reports ``not_implemented`` and refuses to predict, rather
than fabricating a probability. Heavy dependencies (joblib/scikit-learn) are
imported lazily so the API starts without them.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from ..utils.config import BACKEND_ROOT, settings

GATE_MESSAGE = (
    "Classifier is not available: training gate (>=12 complete rows per class, "
    "including a real negative class) is not met for the current seed data."
)


def model_path() -> Path:
    """Resolve the configured classifier artifact path."""
    configured = Path(settings.classifier_model_path)
    if not configured.is_absolute():
        configured = BACKEND_ROOT / configured
    return configured.resolve()


def classifier_status() -> dict[str, Any]:
    """Report implementation status without claiming a loaded model."""
    artifact = model_path()
    return {
        "status": "not_implemented",
        "artifact_path": str(artifact),
        "artifact_exists": artifact.is_file(),
        "note": GATE_MESSAGE,
    }


def load_classifier() -> Any:
    """Load the trained artifact if one exists; otherwise fail honestly."""
    artifact = model_path()
    if not artifact.is_file():
        raise RuntimeError(GATE_MESSAGE)
    import joblib  # Lazy: only needed once a real artifact exists.

    return joblib.load(artifact)


def predict_risk(features: Mapping[str, Any]) -> dict[str, Any]:
    """Predict from a feature mapping; refuses while the gate blocks training."""
    model = load_classifier()
    values = [float(value) for value in features.values()]
    if hasattr(model, "predict_proba"):
        probability = float(model.predict_proba([values])[0][-1])
        return {"status": "computed", "probability": probability}
    prediction = int(model.predict([values])[0])
    return {"status": "computed", "prediction": prediction}
