from app.models import User
from app.security import create_access_token, create_email_verification_token


def _register_and_verify(client, db_session, email, username, role="user"):
    reg_resp = client.post(
        "/auth/register",
        json={"username": username, "email": email, "password": "password123"},
    )
    user_id = reg_resp.json()["id"]
    
    # Verify email
    verify_token = create_email_verification_token(user_id)
    client.get(f"/auth/verify-email?token={verify_token}")
    
    # Update role directly in db if needed
    if role != "user":
        db_user = db_session.get(User, user_id)
        db_user.role = role
        db_session.commit()
        db_session.refresh(db_user)
        
    access_token = create_access_token(data={"sub": str(user_id)})
    return {"Authorization": f"Bearer {access_token}"}, user_id


def test_read_me_success(client, db_session):
    headers, user_id = _register_and_verify(client, db_session, "user@example.com", "myuser")
    response = client.get("/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "user@example.com"
    assert data["username"] == "myuser"
    assert data["role"] == "user"


def test_avatar_update_forbidden_for_non_admin(client, db_session):
    headers, user_id = _register_and_verify(client, db_session, "user@example.com", "myuser")
    
    # Attempt to upload avatar
    response = client.patch(
        "/me/avatar",
        files={"file": ("avatar.png", b"fakeimagebytes", "image/png")},
        headers=headers,
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Недостатньо прав для виконання цієї операції."


def test_avatar_update_success_for_admin(client, db_session, mock_cloudinary):
    headers, user_id = _register_and_verify(client, db_session, "admin@example.com", "adminuser", role="admin")
    
    # Admin uploads avatar
    response = client.patch(
        "/me/avatar",
        files={"file": ("avatar.png", b"fakeimagebytes", "image/png")},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["avatar_url"] == "http://mock-cloudinary.com/avatar.jpg"
