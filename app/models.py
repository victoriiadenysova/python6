from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    """
    User database model representing a registered application user.

    Attributes:
        id (int): Primary key identifier.
        username (str): The display username of the user.
        email (str): The unique email address (used for login and verification).
        hashed_password (str): The hashed password.
        is_verified (bool): Flag indicating whether the user's email has been verified.
        avatar_url (str, optional): URL to the user's avatar image.
        role (str): The access control role ("user" or "admin").
        created_at (datetime): The timestamp when the user account was created.
        contacts (list of Contact): The list of contacts belonging to the user.
    """
    __tablename__ = "users"
    __table_args__ = {"extend_existing": True}
    __mapper_args__ = {}

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    role: Mapped[str] = mapped_column(String(50), default="user", server_default="user", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    contacts: Mapped[list["Contact"]] = relationship(back_populates="owner", cascade="all, delete-orphan")


class Contact(Base):
    """
    Contact database model representing a contact entry in the address book.

    Attributes:
        id (int): Primary key identifier.
        first_name (str): The first name of the contact.
        last_name (str): The last name of the contact.
        email (str): The email address of the contact.
        phone (str): The phone number of the contact.
        birthday (date): The contact's birth date.
        additional_data (str, optional): Additional note or details.
        owner_id (int): Foreign key referencing the user who owns this contact.
        owner (User): Relationship back to the owner User.
    """
    __tablename__ = "contacts"
    __table_args__ = {"extend_existing": True}
    __mapper_args__ = {}

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(50), nullable=False)
    birthday: Mapped[date] = mapped_column(Date, nullable=False)
    additional_data: Mapped[str | None] = mapped_column(Text, nullable=True)

    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    owner: Mapped["User"] = relationship(back_populates="contacts")
