from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.orm import Session

from app.config import settings
from app.crud import users as users_crud
from app.database import get_db
from app.dependencies import RoleChecker, get_current_user, redis_client
from app.models import User
from app.schemas import UserResponse
from app.services.cloudinary import upload_avatar

router = APIRouter(prefix="/me", tags=["users"])

limiter = Limiter(key_func=get_remote_address)


@router.get("", response_model=UserResponse)
@limiter.limit(settings.me_rate_limit)
def read_me(request: Request, current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user profile. Rate-limited.

    :param request: The incoming HTTP request.
    :type request: Request
    :param current_user: The authenticated User model instance.
    :type current_user: User
    :return: The current user details.
    :rtype: User
    """
    return current_user


@router.patch("/avatar", response_model=UserResponse)
async def update_avatar(
    file: UploadFile,
    current_user: User = Depends(RoleChecker(["admin"])),
    db: Session = Depends(get_db),
):
    """
    Upload or replace user avatar via Cloudinary.
    Only users with the 'admin' role can hit this endpoint.

    :param file: The avatar image file to upload.
    :type file: UploadFile
    :param current_user: The authenticated admin User.
    :type current_user: User
    :param db: The database session instance.
    :type db: Session
    :raises HTTPException: If Cloudinary upload fails or permissions are insufficient.
    :return: The updated User object.
    :rtype: User
    """
    try:
        url = upload_avatar(file, current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    
    # Update user in DB
    updated_user = users_crud.update_avatar_url(db, current_user, url)
    
    # Invalidate Redis cache
    try:
        await redis_client.delete(f"user:{current_user.id}")
    except Exception:
        # Log or pass cache issues silently so API is robust
        pass
        
    return updated_user
