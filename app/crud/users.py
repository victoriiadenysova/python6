from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.security import hash_password


def get_user_by_email(db: Session, email: str) -> User | None:
    """
    Retrieve a user from the database by email address.

    :param db: The database session instance.
    :type db: Session
    :param email: The email address to look up.
    :type email: str
    :return: The User database object if found, otherwise None.
    :rtype: User | None
    """
    return db.scalars(select(User).where(User.email == email)).first()


def create_user(db: Session, *, username: str, email: str, password: str, role: str = "user") -> User:
    """
    Create and save a new user inside the database.

    :param db: The database session instance.
    :type db: Session
    :param username: The display username of the user.
    :type username: str
    :param email: The email address of the user.
    :type email: str
    :param password: The plain text password to hash.
    :type password: str
    :param role: The authorization access role ("user" or "admin"). Defaults to "user".
    :type role: str
    :return: The created User object.
    :rtype: User
    """
    user = User(
        username=username,
        email=email,
        hashed_password=hash_password(password),
        is_verified=False,
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def verify_user_email(db: Session, user: User) -> User:
    """
    Mark the user's email status as verified.

    :param db: The database session instance.
    :type db: Session
    :param user: The User database object.
    :type user: User
    :return: The updated User object.
    :rtype: User
    """
    user.is_verified = True
    db.commit()
    db.refresh(user)
    return user


def update_avatar_url(db: Session, user: User, url: str) -> User:
    """
    Update the user's avatar URL.

    :param db: The database session instance.
    :type db: Session
    :param user: The User database object.
    :type user: User
    :param url: The secure URL path to the new avatar image.
    :type url: str
    :return: The updated User object.
    :rtype: User
    """
    user.avatar_url = url
    db.commit()
    db.refresh(user)
    return user


def update_user_password(db: Session, user: User, password: str) -> User:
    """
    Update the password for a user.

    :param db: The database session instance.
    :type db: Session
    :param user: The User database object.
    :type user: User
    :param password: The plain text new password.
    :type password: str
    :return: The updated User object.
    :rtype: User
    """
    user.hashed_password = hash_password(password)
    db.commit()
    db.refresh(user)
    return user
