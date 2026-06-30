from app.security import (
    create_email_verification_token,
    create_password_reset_token,
    create_refresh_token,
)


def test_register_user_success(client):
    response = client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "securepassword"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "bob"
    assert data["email"] == "bob@example.com"
    assert data["role"] == "user"
    assert data["is_verified"] is False
    assert "id" in data


def test_register_user_conflict(client):
    client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "securepassword"},
    )
    response = client.post(
        "/auth/register",
        json={"username": "bob2", "email": "bob@example.com", "password": "anotherpassword"},
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Користувач з такою електронною адресою вже існує."


def test_login_success(client):
    # Register first
    client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "securepassword"},
    )
    
    # Login
    response = client.post(
        "/auth/login",
        json={"email": "bob@example.com", "password": "securepassword"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_credentials(client):
    response = client.post(
        "/auth/login",
        json={"email": "nonexistent@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_verify_email_success(client, db_session):
    # Register user
    response = client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "securepassword"},
    )
    user_id = response.json()["id"]
    token = create_email_verification_token(user_id)

    # Verify
    verify_response = client.get(f"/auth/verify-email?token={token}")
    assert verify_response.status_code == 200
    assert verify_response.json()["message"] == "Email успішно підтверджено!"


def test_verify_email_invalid_token(client):
    verify_response = client.get("/auth/verify-email?token=invalidtoken")
    assert verify_response.status_code == 400
    assert verify_response.json()["detail"] == "Невірний або прострочений токен верифікації."


def test_token_refresh_success(client):
    # Register user
    response = client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "securepassword"},
    )
    user_id = response.json()["id"]
    
    # Create refresh token
    refresh_token = create_refresh_token(data={"sub": str(user_id)})
    
    # Refresh token
    refresh_response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_response.status_code == 200
    data = refresh_response.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_token_refresh_invalid(client):
    refresh_response = client.post(
        "/auth/refresh",
        json={"refresh_token": "invalid_refresh_token"},
    )
    assert refresh_response.status_code == 401
    assert refresh_response.json()["detail"] == "Недійсний або прострочений токен оновлення."


def test_password_reset_flow(client):
    # Register
    client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "securepassword"},
    )
    
    # Request reset
    req_response = client.post(
        "/auth/password-reset-request",
        json={"email": "bob@example.com"},
    )
    assert req_response.status_code == 200
    
    # Token generated manually for testing reset confirmation
    token = create_password_reset_token("bob@example.com")
    
    # Confirm reset
    confirm_response = client.post(
        "/auth/password-reset-confirm",
        json={"token": token, "new_password": "newsecurepassword"},
    )
    assert confirm_response.status_code == 200
    assert confirm_response.json()["message"] == "Пароль успішно змінено!"
    
    # Login with new password
    login_response = client.post(
        "/auth/login",
        json={"email": "bob@example.com", "password": "newsecurepassword"},
    )
    assert login_response.status_code == 200
