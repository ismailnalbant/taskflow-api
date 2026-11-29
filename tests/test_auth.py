def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == 201
    assert response.json()["username"] == "testuser"
    assert response.json()["email"] == "test@example.com"
    assert "hashed_password" not in response.json()


def test_register_rejects_duplicate_username(client):
    payload = {
        "username": "testuser",
        "email": "first@example.com",
        "password": "password123"
    }
    assert client.post("/auth/register", json=payload).status_code == 201

    duplicate = {
        "username": "testuser",
        "email": "second@example.com",
        "password": "password123"
    }
    response = client.post("/auth/register", json=duplicate)

    assert response.status_code == 409
    assert response.json()["detail"] == "Username or email already registered"


def test_register_rejects_duplicate_email(client):
    payload = {
        "username": "firstuser",
        "email": "same@example.com",
        "password": "password123"
    }
    assert client.post("/auth/register", json=payload).status_code == 201

    duplicate = {
        "username": "seconduser",
        "email": "same@example.com",
        "password": "password123"
    }
    response = client.post("/auth/register", json=duplicate)

    assert response.status_code == 409
    assert response.json()["detail"] == "Username or email already registered"


def test_register_validates_user_input(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "ab",
            "email": "not-an-email",
            "password": "short"
        }
    )

    assert response.status_code == 422


def test_login_user(client):
    client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        }
    )

    response = client.post(
        "/auth/login",
        data={
            "username": "testuser",
            "password": "password123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_with_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        }
    )

    response = client.post(
        "/auth/login",
        data={
            "username": "testuser",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401


def test_get_current_user(client):
    client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/auth/login",
        data={
            "username": "testuser",
            "password": "password123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["username"] == "testuser"
    assert response.json()["email"] == "test@example.com"


def test_get_current_user_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_get_current_user_with_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid.token.value"}
    )

    assert response.status_code == 401
