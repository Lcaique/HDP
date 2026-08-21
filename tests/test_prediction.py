from app.prediction import predict_record


SAMPLE = {
    "Age": 54,
    "Sex": "M",
    "ChestPainType": "ASY",
    "RestingBP": 140,
    "Cholesterol": 237,
    "FastingBS": 0,
    "RestingECG": "Normal",
    "MaxHR": 130,
    "ExerciseAngina": "Y",
    "Oldpeak": 1.5,
    "ST_Slope": "Flat",
}


def test_selected_model_prediction_has_explanation(app):
    with app.app_context():
        result = predict_record(SAMPLE)
    assert result["model_name"] == "Random Forest"
    assert 0 <= result["probability"] <= 1
    assert result["classification"] in (0, 1)
    assert len(result["explanations"]) == 5


def test_all_models_generate_probabilities(app):
    with app.app_context():
        for model in ["Logistic Regression", "Random Forest", "SVM", "KNN"]:
            result = predict_record(SAMPLE, model)
            assert result["model_name"] == model
            assert 0 <= result["probability"] <= 1

