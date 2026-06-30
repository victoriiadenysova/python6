from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.crud import users as users_crud
from app.database import get_db
from app.dependencies import redis_client
from app.models import User
from app.schemas import (
    MessageResponse,
    PasswordResetConfirm,
    PasswordResetRequest,
    TokenRefreshRequest,
    TokenResponse,
    UserCreate,
    UserLogin,
    UserResponse,
)
from app.security import (
    create_access_token,
    create_email_verification_token,
    create_password_reset_token,
    create_refresh_token,
    decode_email_verification_token,
    decode_password_reset_token,
    decode_refresh_token,
    verify_password,
)
from app.services.email import send_password_reset_email, send_verification_email

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(body: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user. Sends a verification email.

    :param body: Details for creating the user.
    :type body: UserCreate
    :param db: The database session instance.
    :type db: Session
    :raises HTTPException: If a user with the provided email already exists.
    :return: The registered User object.
    :rtype: User
    """
    existing = users_crud.get_user_by_email(db, body.email)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Користувач з такою електронною адресою вже існує.",
        )
    user = users_crud.create_user(
        db,
        username=body.username,
        email=body.email,
        password=body.password,
    )
    # Send verification email (fire-and-forget)
    token = create_email_verification_token(user.id)
    send_verification_email(user.email, token)
    return user


@router.post("/login", response_model=TokenResponse)
def login(body: UserLogin, db: Session = Depends(get_db)):
    """
    Authenticate user credentials and return access and refresh tokens.

    :param body: Login credentials (email, password).
    :type body: UserLogin
    :param db: The database session instance.
    :type db: Session
    :raises HTTPException: If credentials are invalid.
    :return: TokenResponse containing access and refresh tokens.
    :rtype: TokenResponse
    """
    user = users_crud.get_user_by_email(db, body.email)
    if user is None or not verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.get("/verify-email", response_model=MessageResponse)
async def verify_email(token: str = Query(...), db: Session = Depends(get_db)):
    """
    Verify user email by decoding the token from the email verification link.

    :param token: The verification JWT token.
    :type token: str
    :param db: The database session instance.
    :type db: Session
    :raises HTTPException: If the token is invalid or the user is not found.
    :return: Status message.
    :rtype: MessageResponse
    """
    user_id = decode_email_verification_token(token)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Невірний або прострочений токен верифікації.",
        )
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Користувача не знайдено.",
        )
    if user.is_verified:
        return MessageResponse(message="Email вже підтверджено.")

    users_crud.verify_user_email(db, user)
    
    # Invalidate cache since is_verified changed
    try:
        await redis_client.delete(f"user:{user.id}")
    except Exception:
        pass
        
    return MessageResponse(message="Email успішно підтверджено!")


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(body: TokenRefreshRequest, db: Session = Depends(get_db)):
    """
    Exchange a valid refresh token for a new set of access and refresh tokens.

    :param body: TokenRefreshRequest schema containing the refresh token.
    :type body: TokenRefreshRequest
    :param db: The database session instance.
    :type db: Session
    :raises HTTPException: If the refresh token is invalid, expired, or user not found.
    :return: New TokenResponse tokens.
    :rtype: TokenResponse
    """
    payload = decode_refresh_token(body.refresh_token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недійсний або прострочений токен оновлення.",
        )
    user_id_str = payload.get("sub")
    if user_id_str is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недійсний або прострочений токен оновлення.",
        )
    try:
        user_id = int(user_id_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недійсний або прострочений токен оновлення.",
        )
        
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Користувача не знайдено.",
        )
        
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/password-reset-request", response_model=MessageResponse)
def password_reset_request(body: PasswordResetRequest, db: Session = Depends(get_db)):
    """
    Request a password reset link. Generates a token and sends an email.

    :param body: The request payload containing the email.
    :type body: PasswordResetRequest
    :param db: The database session instance.
    :type db: Session
    :return: Message confirmation.
    :rtype: MessageResponse
    """
    user = users_crud.get_user_by_email(db, body.email)
    if user is not None:
        token = create_password_reset_token(user.email)
        send_password_reset_email(user.email, token)
    # Return success regardless to prevent user enumeration
    return MessageResponse(message="Якщо електронна адреса існує, лист для скидання пароля надіслано.")


@router.post("/password-reset-confirm", response_model=MessageResponse)
async def password_reset_confirm(body: PasswordResetConfirm, db: Session = Depends(get_db)):
    """
    Confirm password reset using the tokenized verification link.

    :param body: The payload with the token and new password.
    :type body: PasswordResetConfirm
    :param db: The database session.
    :type db: Session
    :raises HTTPException: If token is invalid or user not found.
    :return: Status message.
    :rtype: MessageResponse
    """
    email = decode_password_reset_token(body.token)
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Недійсний або прострочений токен скидання пароля.",
        )
    user = users_crud.get_user_by_email(db, email)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Користувача не знайдено.",
        )
        
    users_crud.update_user_password(db, user, body.new_password)
    
    # Invalidate Redis cache
    try:
        await redis_client.delete(f"user:{user.id}")
    except Exception:
        pass
        
    return MessageResponse(message="Пароль успішно змінено!")
