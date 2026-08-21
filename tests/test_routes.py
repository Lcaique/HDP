from tests.conftest import login


VALID_FORM = {
    "model_name": "selected",
    "age": "54",
    "sex": "M",
    "chest_pain": "ASY",
    "resting_bp": "140",
    "cholesterol": "237",
    "fasting_bs": "0",
    "resting_ecg": "Normal",
    "max_hr": "130",
    "exercise_angina": "Y",
    "oldpeak": "1.5",
    "st_slope": "Flat",
}


def test_assessment_post_renders_result(client):
    login(client)
    response = client.post("/assessment", data=VALID_FORM)
    assert response.status_code == 200
    assert b"Model result" in response.data
    assert b"Random Forest" in response.data
    assert b"Clinical safety notice" in response.data


def test_invalid_clinical_range_is_rejected(client):
    login(client)
    invalid = {**VALID_FORM, "resting_bp": "0"}
    response = client.post("/assessment", data=invalid)
    assert response.status_code == 200
    assert b"Number must be between 60 and 240" in response.data


def test_security_headers(client):
    response = client.get("/login")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
