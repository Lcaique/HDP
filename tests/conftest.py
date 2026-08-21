import pytest

from app import create_app
from app.extensions import db
from app.models import User
from config import TestConfig


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        clinician = User(email="clinician@example.org", role="clinician")
        clinician.set_password("ClinicianTest!2026")
        admin = User(email="admin@example.org", role="admin")
        admin.set_password("AdminTest!2026")
        db.session.add_all([clinician, admin])
        db.session.commit()
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, email="clinician@example.org", password="ClinicianTest!2026"):
    return client.post("/login", data={"email": email, "password": password}, follow_redirects=True)

