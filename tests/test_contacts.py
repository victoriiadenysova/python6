from datetime import date, timedelta
from app.security import create_access_token, create_email_verification_token


def _get_auth_headers(client, email="user@example.com", username="user"):
    # Register user
    reg_resp = client.post(
        "/auth/register",
        json={"username": username, "email": email, "password": "password123"},
    )
    user_id = reg_resp.json()["id"]
    
    # Verify email
    verify_token = create_email_verification_token(user_id)
    client.get(f"/auth/verify-email?token={verify_token}")
    
    # Create JWT access token
    access_token = create_access_token(data={"sub": str(user_id)})
    return {"Authorization": f"Bearer {access_token}"}


def test_create_contact_success(client):
    headers = _get_auth_headers(client)
    contact_data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "phone": "+380501234567",
        "birthday": "1990-05-15",
        "additional_data": "Some notes",
    }
    response = client.post("/contacts", json=contact_data, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["first_name"] == "John"
    assert data["last_name"] == "Doe"
    assert data["email"] == "john@example.com"
    assert "id" in data


def test_get_contact_not_found(client):
    headers = _get_auth_headers(client)
    response = client.get("/contacts/9999", headers=headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Контакт не знайдено"


def test_list_contacts_and_filter(client):
    headers = _get_auth_headers(client)
    
    # Create two contacts
    client.post(
        "/contacts",
        json={
            "first_name": "Alice",
            "last_name": "Smith",
            "email": "alice@example.com",
            "phone": "12345",
            "birthday": "1995-10-10",
        },
        headers=headers,
    )
    client.post(
        "/contacts",
        json={
            "first_name": "Bob",
            "last_name": "Jones",
            "email": "bob@example.com",
            "phone": "67890",
            "birthday": "1993-01-01",
        },
        headers=headers,
    )

    # Get list
    response = client.get("/contacts", headers=headers)
    assert response.status_code == 200
    contacts = response.json()
    assert len(contacts) == 2

    # Filter by name
    filter_response = client.get("/contacts?first_name=Ali", headers=headers)
    assert filter_response.status_code == 200
    filtered = filter_response.json()
    assert len(filtered) == 1
    assert filtered[0]["first_name"] == "Alice"


def test_upcoming_birthdays(client):
    headers = _get_auth_headers(client)
    
    # Create contact with birthday tomorrow
    tomorrow = date.today() + timedelta(days=1)
    client.post(
        "/contacts",
        json={
            "first_name": "Birthday",
            "last_name": "Boy",
            "email": "bb@example.com",
            "phone": "111",
            "birthday": tomorrow.isoformat(),
        },
        headers=headers,
    )
    
    # Create contact with birthday in 10 days
    in_ten_days = date.today() + timedelta(days=10)
    client.post(
        "/contacts",
        json={
            "first_name": "Far",
            "last_name": "Away",
            "email": "fa@example.com",
            "phone": "222",
            "birthday": in_ten_days.isoformat(),
        },
        headers=headers,
    )

    # Get upcoming within 7 days
    response = client.get("/contacts/upcoming-birthdays?days=7", headers=headers)
    assert response.status_code == 200
    upcoming = response.json()
    assert len(upcoming) == 1
    assert upcoming[0]["first_name"] == "Birthday"


def test_update_contact(client):
    headers = _get_auth_headers(client)
    
    # Create contact
    create_resp = client.post(
        "/contacts",
        json={
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "phone": "123",
            "birthday": "1990-05-15",
        },
        headers=headers,
    )
    contact_id = create_resp.json()["id"]

    # Update contact
    update_resp = client.put(
        f"/contacts/{contact_id}",
        json={"first_name": "Johnny"},
        headers=headers,
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["first_name"] == "Johnny"
    assert update_resp.json()["last_name"] == "Doe"


def test_delete_contact(client):
    headers = _get_auth_headers(client)
    
    # Create contact
    create_resp = client.post(
        "/contacts",
        json={
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "phone": "123",
            "birthday": "1990-05-15",
        },
        headers=headers,
    )
    contact_id = create_resp.json()["id"]

    # Delete contact
    delete_resp = client.delete(f"/contacts/{contact_id}", headers=headers)
    assert delete_resp.status_code == 204

    # Verify contact is gone
    get_resp = client.get(f"/contacts/{contact_id}", headers=headers)
    assert get_resp.status_code == 404
