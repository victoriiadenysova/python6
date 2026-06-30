from datetime import date, timedelta

from sqlalchemy import and_, extract, or_, select
from sqlalchemy.orm import Session

from app.models import Contact
from app.schemas import ContactCreate, ContactUpdate


def create_contact(db: Session, payload: ContactCreate, owner_id: int) -> Contact:
    """
    Create a new contact entry in the database.

    :param db: The database session instance.
    :type db: Session
    :param payload: Contact creation parameters.
    :type payload: ContactCreate
    :param owner_id: The primary key user ID of the owner.
    :type owner_id: int
    :return: The created Contact database object.
    :rtype: Contact
    """
    contact = Contact(**payload.model_dump(), owner_id=owner_id)
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


def get_contact(db: Session, contact_id: int, owner_id: int) -> Contact | None:
    """
    Retrieve a contact from the database by its ID and owner ID.

    :param db: The database session instance.
    :type db: Session
    :param contact_id: The primary key identifier of the contact.
    :type contact_id: int
    :param owner_id: The primary key user ID of the owner.
    :type owner_id: int
    :return: The Contact object if found, otherwise None.
    :rtype: Contact | None
    """
    return db.scalars(
        select(Contact).where(Contact.id == contact_id, Contact.owner_id == owner_id)
    ).first()


def get_contacts(
    db: Session,
    owner_id: int,
    *,
    first_name: str | None,
    last_name: str | None,
    email: str | None,
    skip: int = 0,
    limit: int = 100,
) -> list[Contact]:
    """
    Retrieve a list of contacts with pagination, optionally filtered by first name, last name, or email.

    :param db: The database session instance.
    :type db: Session
    :param owner_id: The primary key user ID of the owner.
    :type owner_id: int
    :param first_name: Optional filter string for first name (case-insensitive partial match).
    :type first_name: str | None
    :param last_name: Optional filter string for last name (case-insensitive partial match).
    :type last_name: str | None
    :param email: Optional filter string for email (case-insensitive partial match).
    :type email: str | None
    :param skip: Number of records to skip. Defaults to 0.
    :type skip: int
    :param limit: Maximum number of records to return. Defaults to 100.
    :type limit: int
    :return: A list of Contact objects matching the query.
    :rtype: list[Contact]
    """
    stmt = select(Contact).where(Contact.owner_id == owner_id)
    if first_name is not None:
        stmt = stmt.where(Contact.first_name.ilike(f"%{first_name}%"))
    if last_name is not None:
        stmt = stmt.where(Contact.last_name.ilike(f"%{last_name}%"))
    if email is not None:
        stmt = stmt.where(Contact.email.ilike(f"%{email}%"))
    stmt = stmt.offset(skip).limit(limit).order_by(Contact.id)
    return list(db.scalars(stmt).all())


def update_contact(db: Session, contact: Contact, payload: ContactUpdate) -> Contact:
    """
    Update details of an existing contact.

    :param db: The database session instance.
    :type db: Session
    :param contact: The Contact database object to modify.
    :type contact: Contact
    :param payload: Contact updates.
    :type payload: ContactUpdate
    :return: The updated Contact object.
    :rtype: Contact
    """
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(contact, key, value)
    db.commit()
    db.refresh(contact)
    return contact


def delete_contact(db: Session, contact: Contact) -> None:
    """
    Delete a contact record from the database.

    :param db: The database session instance.
    :type db: Session
    :param contact: The Contact database object to remove.
    :type contact: Contact
    """
    db.delete(contact)
    db.commit()


def _month_day_tuples_window(start: date, days: int) -> list[tuple[int, int]]:
    """
    Build a list of (month, day) tuples representing a date window lookahead.

    :param start: The starting date.
    :type start: date
    :param days: Number of days in the window.
    :type days: int
    :return: List of month and day tuples.
    :rtype: list[tuple[int, int]]
    """
    pairs: list[tuple[int, int]] = []
    for i in range(days):
        d = start + timedelta(days=i)
        pairs.append((d.month, d.day))
    return pairs


def get_upcoming_birthdays(db: Session, owner_id: int, *, days: int = 7) -> list[Contact]:
    """
    Retrieve all contacts belonging to the owner whose birthdays occur within the upcoming calendar day window.

    :param db: The database session instance.
    :type db: Session
    :param owner_id: The primary key user ID of the owner.
    :type owner_id: int
    :param days: The calendar day window size. Defaults to 7.
    :type days: int
    :return: List of matching Contact objects.
    :rtype: list[Contact]
    """
    today = date.today()
    pairs = _month_day_tuples_window(today, days)
    clauses = [
        and_(extract("month", Contact.birthday) == m, extract("day", Contact.birthday) == dom)
        for m, dom in pairs
    ]
    stmt = (
        select(Contact)
        .where(Contact.owner_id == owner_id)
        .where(or_(*clauses))
        .order_by(Contact.last_name, Contact.first_name)
    )
    return list(db.scalars(stmt).all())
