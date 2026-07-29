from tests.conftest import auth_headers, login, make_user


def test_login_success_and_me(client, db_session):
    make_user(db_session, "admin_test", "admin")
    token = login(client, "admin_test")
    res = client.get("/api/auth/me", headers=auth_headers(token))
    assert res.status_code == 200
    assert res.json()["username"] == "admin_test"


def test_login_wrong_password(client, db_session):
    make_user(db_session, "someone", "dokter")
    res = client.post("/api/auth/login", data={"username": "someone", "password": "wrong"})
    assert res.status_code == 401


def test_endpoint_requires_auth(client, db_session):
    res = client.get("/api/patients")
    assert res.status_code == 401


def test_rbac_forbidden_for_wrong_role(client, db_session):
    make_user(db_session, "nurse1", "perawat")
    token = login(client, "nurse1")
    res = client.post(
        "/api/patients",
        json={"name": "Test Pasien", "gender": "L"},
        headers=auth_headers(token),
    )
    assert res.status_code == 403
