from datetime import date
from app.crud.users import (
    get_user_by_email,
    create_user,
    verify_user_email,
    update_avatar_url,
    update_user_password,
)
from app.crud.contacts import (
    create_contact,
    get_contact,
    get_contacts,
    update_contact,
    delete_contact,
)
from app.schemas import ContactCreate, ContactUpdate


def test_crud_user_operations(db_session):
    # Test create user
    user = create_user(db_session, username="bob", email="bob@test.com", password="password")
    assert user.id is not None
    assert user.username == "bob"
    assert user.is_verified is False
    assert user.role == "user"

    # Test get user by email
    user_by_email = get_user_by_email(db_session, "bob@test.com")
    assert user_by_email is not None
    assert user_by_email.id == user.id

    # Test verify user email
    verified_user = verify_user_email(db_session, user)
    assert verified_user.is_verified is True

    # Test update avatar
    avatar_user = update_avatar_url(db_session, user, "http://image.com/img.png")
    assert avatar_user.avatar_url == "http://image.com/img.png"

    # Test update password
    old_hash = user.hashed_password
    updated_pass_user = update_user_password(db_session, user, "newpassword")
    assert updated_pass_user.hashed_password != old_hash


def test_crud_contact_operations(db_session):
    # Setup owner user
    user = create_user(db_session, username="owner", email="owner@test.com", password="password")
    
    # Test create contact
    payload = ContactCreate(
        first_name="Jane",
        last_name="Doe",
        email="jane@test.com",
        phone="555-5555",
        birthday=date(1991, 6, 20),
    )
    contact = create_contact(db_session, payload, owner_id=user.id)
    assert contact.id is not None
    assert contact.first_name == "Jane"
    assert contact.owner_id == user.id

    # Test get contact
    retrieved = get_contact(db_session, contact.id, owner_id=user.id)
    assert retrieved is not None
    assert retrieved.id == contact.id

    # Test get contacts list and filtering
    contacts = get_contacts(db_session, user.id, first_name="Ja", last_name=None, email=None)
    assert len(contacts) == 1
    assert contacts[0].first_name == "Jane"

    # Test update contact
    update_payload = ContactUpdate(first_name="Janet")
    updated = update_contact(db_session, contact, update_payload)
    assert updated.first_name == "Janet"

    # Test delete contact
    delete_contact(db_session, contact)
    assert get_contact(db_session, contact.id, owner_id=user.id) is None
