from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.crud import contacts as contacts_crud
from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import ContactCreate, ContactResponse, ContactUpdate

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.post("", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
def create_contact(
    contact: ContactCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a new contact entry for the authenticated user.

    :param contact: Fields of the contact to create.
    :type contact: ContactCreate
    :param db: The database session instance.
    :type db: Session
    :param current_user: The authenticated User object.
    :type current_user: User
    :raises HTTPException: If a contact with the same email already exists.
    :return: The created Contact object.
    :rtype: Contact
    """
    try:
        return contacts_crud.create_contact(db, contact, owner_id=current_user.id)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Контакт з такою електронною адресою вже існує.",
        )


@router.get("", response_model=list[ContactResponse])
def list_contacts(
    first_name: str | None = Query(None, description="Фільтр за ім'ям (частковий збіг)"),
    last_name: str | None = Query(None, description="Фільтр за прізвищем (частковий збіг)"),
    email: str | None = Query(None, description="Фільтр за email (частковий збіг)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List and filter contacts owned by the current authenticated user.

    :param first_name: Optional filter for partial match of first name.
    :type first_name: str | None
    :param last_name: Optional filter for partial match of last name.
    :type last_name: str | None
    :param email: Optional filter for partial match of email address.
    :type email: str | None
    :param skip: Number of records to skip for pagination. Defaults to 0.
    :type skip: int
    :param limit: Maximum number of records to return. Defaults to 100.
    :type limit: int
    :param db: The database session instance.
    :type db: Session
    :param current_user: The authenticated User object.
    :type current_user: User
    :return: List of Contact response objects.
    :rtype: list[Contact]
    """
    return contacts_crud.get_contacts(
        db,
        owner_id=current_user.id,
        first_name=first_name,
        last_name=last_name,
        email=email,
        skip=skip,
        limit=limit,
    )


@router.get("/upcoming-birthdays", response_model=list[ContactResponse])
def upcoming_birthdays(
    days: int = Query(7, ge=1, le=366, description="Кількість найближчих календарних днів"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get all contacts who have birthdays occurring within the next specified days.

    :param days: Number of calendar days lookahead window. Defaults to 7.
    :type days: int
    :param db: The database session instance.
    :type db: Session
    :param current_user: The authenticated User object.
    :type current_user: User
    :return: List of Contact response objects.
    :rtype: list[Contact]
    """
    return contacts_crud.get_upcoming_birthdays(db, owner_id=current_user.id, days=days)


@router.get("/{contact_id}", response_model=ContactResponse)
def get_contact(
    contact_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Retrieve details of a specific contact by its ID.

    :param contact_id: Primary key ID of the contact.
    :type contact_id: int
    :param db: The database session instance.
    :type db: Session
    :param current_user: The authenticated User object.
    :type current_user: User
    :raises HTTPException: If the contact is not found.
    :return: The Contact object details.
    :rtype: Contact
    """
    contact = contacts_crud.get_contact(db, contact_id, owner_id=current_user.id)
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Контакт не знайдено")
    return contact


@router.put("/{contact_id}", response_model=ContactResponse)
def update_contact(
    contact_id: int,
    payload: ContactUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Update field attributes of an existing contact.

    :param contact_id: Primary key ID of the contact.
    :type contact_id: int
    :param payload: Schema fields to update.
    :type payload: ContactUpdate
    :param db: The database session instance.
    :type db: Session
    :param current_user: The authenticated User object.
    :type current_user: User
    :raises HTTPException: If contact not found or new email conflicts with another contact.
    :return: The updated Contact object.
    :rtype: Contact
    """
    contact = contacts_crud.get_contact(db, contact_id, owner_id=current_user.id)
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Контакт не знайдено")
    try:
        return contacts_crud.update_contact(db, contact, payload)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Контакт з такою електронною адресою вже існує.",
        )


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(
    contact_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a specific contact.

    :param contact_id: Primary key ID of the contact.
    :type contact_id: int
    :param db: The database session instance.
    :type db: Session
    :param current_user: The authenticated User object.
    :type current_user: User
    :raises HTTPException: If the contact is not found.
    :return: None.
    :rtype: None
    """
    contact = contacts_crud.get_contact(db, contact_id, owner_id=current_user.id)
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Контакт не знайдено")
    contacts_crud.delete_contact(db, contact)
    return None
