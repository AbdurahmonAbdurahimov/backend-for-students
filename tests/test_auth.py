def test_register(client):
    response = client.post(
        "/api/auth/register",
        json={"full_name": "Alice", "email": "alice@test.com", "password": "password123"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["success"] is True
    assert body["data"]["email"] == "alice@test.com"


def test_register_duplicate_email(client):
    payload = {"full_name": "Bob", "email": "bob@test.com", "password": "password123"}
    client.post("/api/auth/register", json=payload)
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 409


def test_login_success(client):
    client.post(
        "/api/auth/register",
        json={"full_name": "Carol", "email": "carol@test.com", "password": "password123"},
    )
    response = client.post(
        "/api/auth/login",
        json={"email": "carol@test.com", "password": "password123"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_login_wrong_password(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "carol@test.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_me_authenticated(client, auth_headers):
    response = client.get("/api/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["success"] is True


def test_me_unauthenticated(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 403
