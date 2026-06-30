import json
import logging
from datetime import datetime
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import redis.asyncio as aioredis
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User
from app.security import decode_access_token

logger = logging.getLogger(__name__)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Initialize Redis client
redis_client = aioredis.Redis(
    host=settings.redis_host,
    port=settings.redis_port,
    db=settings.redis_db,
    decode_responses=True
)


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Retrieve the current authenticated user by validating the JWT token.
    Uses Redis caching to reduce database lookups.

    :param token: The access token from the Authorization header.
    :type token: str
    :param db: The database session instance.
    :type db: Session
    :raises HTTPException: If the token is invalid, expired, or the user does not exist.
    :return: The authenticated User object.
    :rtype: User
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    user_id_str: str | None = payload.get("sub")
    token_type: str | None = payload.get("token_type")
    
    # Verify this is an access token, not a refresh token or email verify token
    if user_id_str is None or token_type != "access":
        raise credentials_exception
        
    try:
        user_id = int(user_id_str)
    except ValueError:
        raise credentials_exception
        
    # Check cache first
    cache_key = f"user:{user_id}"
    try:
        cached_user = await redis_client.get(cache_key)
        if cached_user:
            user_data = json.loads(cached_user)
            # Reconstruct a detached User instance
            user = User(
                id=user_data["id"],
                username=user_data["username"],
                email=user_data["email"],
                hashed_password=user_data["hashed_password"],
                is_verified=user_data["is_verified"],
                avatar_url=user_data["avatar_url"],
                role=user_data["role"],
                created_at=datetime.fromisoformat(user_data["created_at"]) if user_data.get("created_at") else None
            )
            return user
    except Exception as exc:
        logger.warning("Redis cache error: %s", exc)

    # Fetch from database if cache miss or error
    user = db.get(User, user_id)
    if user is None:
        raise credentials_exception
        
    # Cache user
    try:
        user_dict = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "hashed_password": user.hashed_password,
            "is_verified": user.is_verified,
            "avatar_url": user.avatar_url,
            "role": user.role,
            "created_at": user.created_at.isoformat() if user.created_at else None
        }
        # Cache for 10 minutes (600 seconds)
        await redis_client.setex(cache_key, 600, json.dumps(user_dict))
    except Exception as exc:
        logger.warning("Failed to write to Redis cache: %s", exc)
        
    return user


class RoleChecker:
    """
    Dependency to verify if the authenticated user has one of the allowed roles.
    """
    def __init__(self, allowed_roles: list[str]):
        """
        Initialize the RoleChecker instance.

        :param allowed_roles: A list of allowed roles (e.g. ['admin', 'user']).
        :type allowed_roles: list[str]
        """
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        """
        Check if the current authenticated user has an acceptable role.

        :param current_user: The current authenticated User.
        :type current_user: User
        :raises HTTPException: If the user's role is not authorized (403 Forbidden).
        :return: The validated User object.
        :rtype: User
        """
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостатньо прав для виконання цієї операції.",
            )
        return current_user
