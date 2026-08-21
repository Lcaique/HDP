import json

import joblib
import pandas as pd
from flask import current_app


FEATURE_LABELS = {
    "Age": "Age",
    "Sex": "Sex",
    "ChestPainType": "Chest pain type",
    "RestingBP": "Resting blood pressure",
    "Cholesterol": "Cholesterol",
    "FastingBS": "Fasting blood sugar",
    "RestingECG": "Resting ECG",
    "MaxHR": "Maximum heart rate",
    "ExerciseAngina": "Exercise-induced angina",
    "Oldpeak": "ST depression",
    "ST_Slope": "ST slope",
}


def load_model_files():
    """Load the trained models and the reference values from disk."""
    model_path = current_app.config["MODEL_ARTIFACT"]
    reference_path = current_app.config["REFERENCE_ARTIFACT"]

    models = joblib.load(model_path)
    with open(reference_path, encoding="utf-8") as handle:
        reference = json.load(handle)

    return models, reference


def artifacts_ready():
    model_exists = current_app.config["MODEL_ARTIFACT"].exists()
    reference_exists = current_app.config["REFERENCE_ARTIFACT"].exists()
    return model_exists and reference_exists


def predict_record(record, requested_model="selected"):
    """Predict one record and return a simple explanation of the result."""
    if not artifacts_ready():
        raise RuntimeError("Model artifacts are unavailable. Run scripts/train_models.py first.")

    models, reference = load_model_files()

    if requested_model == "selected":
        selected_name = models["selected_model"]
    else:
        selected_name = requested_model

    if selected_name not in models["pipelines"]:
        raise ValueError("Unknown model selection")

    pipeline = models["pipelines"][selected_name]
    frame = pd.DataFrame([record])
    probability = float(pipeline.predict_proba(frame)[0, 1])

    # Change one value at a time to estimate its effect on the result.
    explanations = []
    for feature, baseline in reference.items():
        changed_record = dict(record)
        changed_record[feature] = baseline
        changed_frame = pd.DataFrame([changed_record])
        changed_probability = float(pipeline.predict_proba(changed_frame)[0, 1])

        explanations.append(
            {
                "feature": feature,
                "label": FEATURE_LABELS[feature],
                "value": record[feature],
                "contribution": probability - changed_probability,
            }
        )

    explanations.sort(key=lambda item: abs(item["contribution"]), reverse=True)

    return {
        "model_name": selected_name,
        "probability": probability,
        "percentage": round(probability * 100),
        "classification": int(probability >= 0.5),
        "explanations": explanations[:5],
    }


def load_evaluation():
    """Read the saved model evaluation results."""
    path = current_app.config["METRICS_ARTIFACT"]
    if not path.exists():
        return None

    with open(path, encoding="utf-8") as handle:
        return json.load(handle)
