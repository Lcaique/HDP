"""Train and compare the four machine-learning models used by the project."""

import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "heart.csv"
ARTIFACT_DIR = ROOT / "artifacts"
TARGET = "HeartDisease"
NUMERIC = ["Age", "RestingBP", "Cholesterol", "MaxHR", "Oldpeak"]
CATEGORICAL = ["Sex", "ChestPainType", "FastingBS", "RestingECG", "ExerciseAngina", "ST_Slope"]
FEATURES = NUMERIC + CATEGORICAL


def clean_dataset(frame):
    """Check the columns and replace impossible zero values with missing values."""
    missing_columns = sorted(set(FEATURES + [TARGET]) - set(frame.columns))
    if missing_columns:
        raise ValueError(f"Dataset is missing columns: {', '.join(missing_columns)}")
    data = frame[FEATURES + [TARGET]].copy()
    original_rows = len(data)
    duplicates = int(data.duplicated().sum())
    data = data.drop_duplicates().reset_index(drop=True)
    zero_counts = {column: int((data[column] == 0).sum()) for column in ["RestingBP", "Cholesterol"]}
    data[["RestingBP", "Cholesterol"]] = data[["RestingBP", "Cholesterol"]].replace(0, np.nan)
    profile = {
        "source_rows": original_rows,
        "training_rows": len(data),
        "duplicates_removed": duplicates,
        "predictor_count": len(FEATURES),
        "target_counts": {str(key): int(value) for key, value in data[TARGET].value_counts().sort_index().items()},
        "implausible_zero_values_treated_as_missing": zero_counts,
    }
    return data, profile


def make_preprocessor():
    """Create the preprocessing steps for numbers and categories."""
    return ColumnTransformer(
        [
            (
                "numeric",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                NUMERIC,
            ),
            (
                "categorical",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("encoder", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                CATEGORICAL,
            ),
        ]
    )


def model_candidates():
    """Return the four models compared in the project."""
    return {
        "Logistic Regression": LogisticRegression(max_iter=2000, class_weight="balanced", C=1.0),
        "Random Forest": RandomForestClassifier(
            n_estimators=500,
            min_samples_leaf=2,
            max_features="sqrt",
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        ),
        "SVM": SVC(C=2.0, kernel="rbf", probability=True, class_weight="balanced", random_state=42),
        "KNN": KNeighborsClassifier(n_neighbors=17, weights="distance", p=2),
    }


def safe_float(value):
    return round(float(value), 6)


def create_pipeline(model):
    """Join preprocessing and one classifier into a single pipeline."""
    return Pipeline(
        [
            ("preprocessor", make_preprocessor()),
            ("model", model),
        ]
    )


def group_metrics(y_true, y_pred, groups):
    """Calculate a small descriptive audit for each sex group."""
    results = []
    for group in sorted(pd.Series(groups).dropna().unique()):
        mask = np.asarray(groups) == group
        group_y = np.asarray(y_true)[mask]
        group_pred = np.asarray(y_pred)[mask]
        tn, fp, fn, tp = confusion_matrix(group_y, group_pred, labels=[0, 1]).ravel()
        results.append(
            {
                "group": str(group),
                "count": int(mask.sum()),
                "accuracy": safe_float(accuracy_score(group_y, group_pred)),
                "recall": safe_float(recall_score(group_y, group_pred, zero_division=0)),
                "false_positive_rate": safe_float(fp / (fp + tn) if fp + tn else 0),
            }
        )
    return results


def reference_values(frame):
    """Find a typical value for every input feature."""
    reference = {}
    for feature in NUMERIC:
        reference[feature] = safe_float(frame[feature].median())
    for feature in CATEGORICAL:
        value = frame[feature].mode(dropna=True).iloc[0]
        reference[feature] = int(value) if isinstance(value, (np.integer, int)) else str(value)
    return reference


def average_cv_scores(cv_result):
    """Convert the cross-validation output into a small dictionary."""
    scores = {}
    metric_names = ["accuracy", "precision", "recall", "f1", "roc_auc"]

    for metric in metric_names:
        scores[metric] = safe_float(cv_result[f"test_{metric}"].mean())

    return scores


def test_scores(y_test, prediction, probability):
    """Calculate the final test metrics for one model."""
    return {
        "accuracy": safe_float(accuracy_score(y_test, prediction)),
        "precision": safe_float(precision_score(y_test, prediction, zero_division=0)),
        "recall": safe_float(recall_score(y_test, prediction, zero_division=0)),
        "f1": safe_float(f1_score(y_test, prediction, zero_division=0)),
        "roc_auc": safe_float(roc_auc_score(y_test, probability)),
        "brier_score": safe_float(brier_score_loss(y_test, probability)),
    }


def metric_table_rows(model_results):
    """Create simple rows for the CSV comparison file."""
    rows = []

    for result in model_results:
        row = {"model": result["name"]}

        for name, value in result["cv"].items():
            row[f"cv_{name}"] = value

        for name, value in result["test"].items():
            row[f"test_{name}"] = value

        rows.append(row)

    return rows


def train():
    """Run the complete training process and save the results."""
    # 1. Load and clean the dataset.
    raw = pd.read_csv(DATA_PATH)
    data, dataset_profile = clean_dataset(raw)

    feature_data = data[FEATURES]
    target_data = data[TARGET].astype(int)

    # 2. Keep 20% of the data for the final test.
    x_train, x_test, y_train, y_test = train_test_split(
        feature_data,
        target_data,
        test_size=0.2,
        stratify=target_data,
        random_state=42,
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    model_results = []

    # 3. Train and evaluate every candidate model.
    for name, estimator in model_candidates().items():
        pipeline = create_pipeline(estimator)

        started = time.perf_counter()
        cv_result = cross_validate(
            pipeline,
            x_train,
            y_train,
            cv=cv,
            scoring=["accuracy", "precision", "recall", "f1", "roc_auc"],
            n_jobs=1,
        )
        cv_seconds = time.perf_counter() - started

        fit_started = time.perf_counter()
        pipeline.fit(x_train, y_train)
        fit_seconds = time.perf_counter() - fit_started

        inference_started = time.perf_counter()
        probability = pipeline.predict_proba(x_test)[:, 1]
        prediction = (probability >= 0.5).astype(int)
        inference_ms = (time.perf_counter() - inference_started) * 1000 / len(x_test)

        result = {
            "name": name,
            "cv": average_cv_scores(cv_result),
            "test": test_scores(y_test, prediction, probability),
            "performance": {
                "cross_validation_seconds": safe_float(cv_seconds),
                "fit_seconds": safe_float(fit_seconds),
                "inference_ms_per_record": safe_float(inference_ms),
            },
            "sex_group_audit": group_metrics(y_test, prediction, x_test["Sex"].to_numpy()),
        }

        model_results.append(result)
        print(f"{name}: CV AUROC={result['cv']['roc_auc']:.3f}; test accuracy={result['test']['accuracy']:.3f}")

    # 4. Select the model with the best average cross-validation AUROC.
    selected = max(model_results, key=lambda item: item["cv"]["roc_auc"])["name"]

    # 5. Retrain every model using the complete dataset for the application.
    deployment_pipelines = {}
    for name, estimator in model_candidates().items():
        pipeline = create_pipeline(estimator)
        pipeline.fit(feature_data, target_data)
        deployment_pipelines[name] = pipeline

    evaluation = {
        "project_title": "Heart Disease Prediction with Supervised Machine Learning Models",
        "selection_rule": "Highest mean five-fold cross-validation AUROC on the training partition",
        "selected_model": selected,
        "dataset": dataset_profile,
        "split": {"training_records": int(len(x_train)), "test_records": int(len(x_test)), "random_state": 42},
        "models": model_results,
        "limitations": [
            "Historical, modest-sized dataset; results may not generalise to current or diverse clinical populations.",
            "The target represents dataset-defined heart-disease presence, not future cardiovascular risk.",
            "Sex-group metrics are descriptive and are not evidence of fairness or clinical validity.",
            "The prototype is not a diagnosis, treatment recommendation or certified medical device.",
        ],
    }

    # 6. Save the models and evaluation files used by Flask.
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"selected_model": selected, "pipelines": deployment_pipelines, "feature_order": FEATURES},
        ARTIFACT_DIR / "models.joblib",
    )
    with open(ARTIFACT_DIR / "evaluation.json", "w", encoding="utf-8") as handle:
        json.dump(evaluation, handle, indent=2)
    with open(ARTIFACT_DIR / "reference_values.json", "w", encoding="utf-8") as handle:
        json.dump(reference_values(feature_data), handle, indent=2)

    metric_rows = metric_table_rows(model_results)
    pd.DataFrame(metric_rows).to_csv(ARTIFACT_DIR / "model_metrics.csv", index=False)

    print(f"Selected model: {selected}")
    return evaluation


if __name__ == "__main__":
    try:
        train()
    except Exception as exc:
        print(f"Training failed: {exc}", file=sys.stderr)
        raise
