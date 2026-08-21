# Heart Disease Prediction with Supervised Machine Learning Models

**Developing a Secure and Clinically Responsible Heart Disease Prediction System**

An academic Flask prototype by **Caique Lima** and **Faizaan Mohammed**. The system compares Logistic Regression, Random Forest, Support Vector Machine (SVM), and K-Nearest Neighbours (KNN) on the public Kaggle Heart Failure Prediction dataset. It provides authenticated healthcare users with a dataset-defined heart-disease classification likelihood and a model-agnostic local sensitivity explanation.

> This prototype is decision support only. It is not a diagnosis, treatment recommendation, future-risk calculator, formal clinical trial, or certified medical device.


## Simple code map

The project uses small files with one clear responsibility:

- `run.py` starts Flask.
- `app/auth.py` handles sign-in and sign-out.
- `app/routes.py` controls the dashboard, form, result and administration pages.
- `app/forms.py` defines and validates the 11 model inputs.
- `app/prediction.py` loads a trained model and generates one result.
- `app/models.py` contains the two simple SQLite tables.
- `scripts/train_models.py` explains the six training stages in order.
- `app/templates/` and `app/static/` contain the visible interface.

## Main features

- Four leakage-aware scikit-learn pipelines
- Five-fold stratified cross-validation and untouched 20% holdout evaluation
- Precision, recall, F1-score, AUROC, Brier score, timing, and sex-group error audit
- Authentication, role-based access control, CSRF protection, secure password hashing, and audit logging
- Validation for all 11 clinical inputs
- Privacy-safe processing: entered clinical values are not written to SQLite
- Local sensitivity explanation created by replacing one feature at a time with the dataset reference value
- Responsive healthcare interface based on the supplied `#256EA3`, `#0A90CD`, `#FCFCFF`, `#000000`, and `#69AE51` theme
- Docker, Render, GitHub Actions, and GitHub Pages configuration

## Dataset

`data/raw/heart.csv` contains 918 records, 11 predictors, and the binary `HeartDisease` target. The training pipeline treats one zero resting-blood-pressure value and 172 zero cholesterol values as unavailable measurements and imputes them inside each training fold.

The dataset combines records originating from the Cleveland, Hungarian, Switzerland, VA Long Beach, and Statlog heart datasets. It is appropriate for an academic classification prototype but is too small, historical, and limited for clinical deployment.

## Evaluated results

The values below come from the fixed stratified 80/20 holdout split (`random_state=42`). Model selection uses the highest mean five-fold cross-validation AUROC on the training partition, not the holdout result.

| Model | CV AUROC | Test accuracy | Test recall | Test F1 | Test AUROC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 92.2% | 87.5% | 87.3% | 88.6% | 93.2% |
| **Random Forest (selected)** | **93.1%** | 89.7% | 93.1% | 90.9% | 92.9% |
| SVM | 91.3% | 88.0% | 91.2% | 89.4% | 93.8% |
| KNN | 91.5% | 90.2% | 91.2% | 91.2% | 94.2% |

The selected model is Random Forest because it achieved the strongest mean cross-validation AUROC. KNN produced the strongest single holdout accuracy and AUROC; these are reported as evaluation evidence, not used retrospectively for selection.

## Local setup

Python 3.12 is recommended.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Open `http://127.0.0.1:5000`.

The trained model files are already included. Running `python scripts/train_models.py`
is optional and is only needed when you want to reproduce the model training.

### Presentation accounts

When `DEMO_MODE=true`, the application creates:

| Role | Email | Password |
|---|---|---|
| Clinician | `hdp@machinelearning.com.au` | `Hdpml@2026` |
| Administrator | `admin@machinelearning.com.au` | `Admin@2026` |

These credentials are strictly for a local or private presentation. Set `DEMO_MODE=false`, replace `SECRET_KEY`, enable secure cookies, and provision users through a controlled process before any wider deployment.

## Testing

```bash
pytest -q
```

The test suite covers authentication, RBAC, invalid credentials, clinical-range validation, prediction across all four models, security headers, and the full assessment route.

## Architecture

```text
Authorised user
      │
      ▼
Flask routes ── CSRF + validation ── scikit-learn pipeline
      │                                      │
      ▼                                      ▼
SQLite users/audit events             likelihood + sensitivity

Clinical inputs are used in-memory and are not stored in SQLite.
```

## Deployment

### Docker

```bash
docker build -t heart-disease-prediction .
docker run --rm -p 8000:8000 -e SECRET_KEY="replace-me" heart-disease-prediction
```

### Render-compatible deployment

`render.yaml` installs dependencies, trains the packaged models, and launches Gunicorn. Configure a strong `SECRET_KEY`, set `COOKIE_SECURE=true`, and disable `DEMO_MODE` for non-presentation environments.

### GitHub Pages

The Pages workflow publishes the static project showcase from `docs/`. GitHub Pages cannot run the Python/Flask application; the live Flask service must be hosted separately.

## Scope exclusions

- Live or identifiable patient data
- Real-time EHR integration
- Mobile application deployment
- Formal clinical trials or prospective validation
- Diagnosis, treatment recommendations, or urgent-care decisions
- Medical-device certification

## Licence and attribution

Project code is provided under the MIT License. Dataset use remains subject to its original licence and attribution requirements. Cite the UCI Heart Disease dataset and the Kaggle combined dataset in academic submissions.
