from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt

from app.config import settings


def hash_password(password: str) -> str:
    """
    Hash a plain text password using bcrypt.

    :param password: The plain text password to hash.
    :type password: str
    :return: The bcrypt hashed password string.
    :rtype: str
    """
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against the hashed database password.

    :param plain_password: The plain text password to verify.
    :type plain_password: str
    :param hashed_password: The hashed password from the database.
    :type hashed_password: str
    :return: True if the passwords match, False otherwise.
    :rtype: bool
    """
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Create a new JWT access token.

    :param data: The data payload to encode.
    :type data: dict
    :param expires_delta: Custom expiration duration. Defaults to settings.access_token_expire_minutes.
    :type expires_delta: timedelta | None
    :return: The encoded JWT access token.
    :rtype: str
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode.update({"exp": expire, "token_type": "access"})
    return jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict | None:
    """
    Decode a JWT access token and return the payload.

    :param token: The JWT access token to decode.
    :type token: str
    :return: The decoded token payload as a dictionary, or None if invalid.
    :rtype: dict | None
    """
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        return payload
    except JWTError:
        return None


def create_email_verification_token(user_id: int) -> str:
    """
    Create a secure email verification token containing the user ID.

    :param user_id: The ID of the registering user.
    :type user_id: int
    :return: The encoded JWT verification token.
    :rtype: str
    """
    expire = datetime.now(timezone.utc) + timedelta(hours=settings.email_verify_token_expire_hours)
    return jwt.encode(
        {"sub": str(user_id), "purpose": "verify", "exp": expire},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def decode_email_verification_token(token: str) -> int | None:
    """
    Decode the email verification token and extract the user ID.

    :param token: The token to decode.
    :type token: str
    :return: The user ID if token is valid, otherwise None.
    :rtype: int | None
    """
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        if payload.get("purpose") != "verify":
            return None
        user_id = payload.get("sub")
        return int(user_id) if user_id is not None else None
    except (JWTError, ValueError):
        return None


def create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Create a new JWT refresh token.

    :param data: The data payload to encode.
    :type data: dict
    :param expires_delta: Custom expiration duration. Defaults to 7 days.
    :type expires_delta: timedelta | None
    :return: The encoded JWT refresh token.
    :rtype: str
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(days=7)
    )
    to_encode.update({"exp": expire, "token_type": "refresh"})
    return jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_refresh_token(token: str) -> dict | None:
    """
    Decode a JWT refresh token and verify its token_type is 'refresh'.

    :param token: The JWT refresh token to decode.
    :type token: str
    :return: The decoded token payload as a dictionary, or None if invalid.
    :rtype: dict | None
    """
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        if payload.get("token_type") == "refresh":
            return payload
        return None
    except JWTError:
        return None


def create_password_reset_token(email: str) -> str:
    """
    Create a secure password reset token containing the user's email.

    :param email: The email of the user.
    :type email: str
    :return: The encoded JWT verification token.
    :rtype: str
    """
    expire = datetime.now(timezone.utc) + timedelta(hours=1)
    return jwt.encode(
        {"sub": email, "purpose": "password_reset", "exp": expire},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def decode_password_reset_token(token: str) -> str | None:
    """
    Decode the password reset token and extract the user's email.

    :param token: The token to decode.
    :type token: str
    :return: The email if the token is valid, otherwise None.
    :rtype: str | None
    """
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        if payload.get("purpose") != "password_reset":
            return None
        email = payload.get("sub")
        return email
    except JWTError:
        return None
