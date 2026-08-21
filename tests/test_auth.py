from tests.conftest import login


def test_protected_route_redirects_to_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.location


def test_valid_login_reaches_dashboard(client):
    response = login(client)
    assert response.status_code == 200
    assert b"Good morning" in response.data
    assert b"clinician@example.org" in response.data


def test_invalid_login_is_rejected(client):
    response = login(client, password="not-the-password")
    assert response.status_code == 200
    assert b"Invalid email or password" in response.data


def test_role_based_admin_access(client):
    login(client)
    assert client.get("/admin").status_code == 403
    client.post("/logout", follow_redirects=True)
    login(client, "admin@example.org", "AdminTest!2026")
    response = client.get("/admin")
    assert response.status_code == 200
    assert b"Access and audit" in response.data

