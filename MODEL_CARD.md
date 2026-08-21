# Model card

## Intended use

This repository is an academic prototype for comparing four supervised binary classifiers on the public combined heart-disease dataset. It demonstrates a secure presentation workflow for authorised users and communicates a dataset-defined classification likelihood.

It is not intended for diagnosis, screening, prognosis, treatment, triage, emergency decisions, or real-world patient care.

## Data and target

- 918 de-identified public records
- 11 predictors: age, sex, chest-pain type, resting blood pressure, cholesterol, fasting blood sugar, resting ECG, maximum heart rate, exercise-induced angina, oldpeak, and ST slope
- Binary target: `HeartDisease`
- Class balance: 410 negative and 508 positive records
- One zero resting-blood-pressure value and 172 zero cholesterol values are treated as missing and imputed within training pipelines

## Evaluation design

- Fixed stratified 80/20 split with `random_state=42`
- Five-fold stratified cross-validation on the 734-record training partition
- Untouched 184-record holdout for final evaluation
- Metrics: accuracy, precision, recall, F1, AUROC, Brier score, timing, and descriptive sex-group error rates
- Selection rule: highest mean cross-validation AUROC

## Selected model

Random Forest was selected with 93.1% mean cross-validation AUROC. On the holdout it achieved 89.7% accuracy, 93.1% recall, 90.9% F1, 92.9% AUROC, and a 0.102 Brier score.

KNN achieved the strongest single holdout AUROC (94.2%) and accuracy (90.2%), but holdout performance was not used for model selection.

## Explanation method

For each feature, the prototype replaces the entered value with the dataset median or mode while holding other values constant, then measures the change in predicted likelihood. This is a local model-sensitivity description. It does not establish causality, medical importance, or a treatment action.

## Limitations and risks

- Small, historical dataset with uncertain representativeness and limited demographic detail
- No external, temporal, or prospective validation
- The target is dataset-defined disease presence, not future cardiovascular risk
- Subgroup samples are uneven; descriptive sex-group results are not proof of fairness
- Predicted probabilities may be miscalibrated for other populations or prevalence settings
- Missingness handling and simplified feature definitions may not match clinical practice
- A plausible output may still be wrong; users can over-trust percentages or explanations

## Privacy and oversight

Only public, de-identified training data is included. The Flask application does not persist assessment inputs. Human review and independent clinical judgement would be mandatory for any future research beyond this demonstration.
