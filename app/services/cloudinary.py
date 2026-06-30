import cloudinary
import cloudinary.uploader
from fastapi import UploadFile

from app.config import settings

# Configure Cloudinary on import (no-op if keys are empty)
cloudinary.config(
    cloud_name=settings.cloudinary_cloud_name,
    api_key=settings.cloudinary_api_key,
    api_secret=settings.cloudinary_api_secret,
    secure=True,
)

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_SIZE_BYTES = 2 * 1024 * 1024  # 2 MB


def upload_avatar(file: UploadFile, user_id: int) -> str:
    """Upload an image to Cloudinary and return the secure URL.

    Raises ValueError for invalid content type or file too large.
    """
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise ValueError(
            f"Unsupported image type '{file.content_type}'. "
            f"Allowed: {', '.join(ALLOWED_CONTENT_TYPES)}"
        )

    # Read content and check size
    content = file.file.read()
    if len(content) > MAX_SIZE_BYTES:
        raise ValueError(f"File too large. Max size is {MAX_SIZE_BYTES // (1024 * 1024)} MB.")

    file.file.seek(0)

    result = cloudinary.uploader.upload(
        file.file,
        folder="avatars",
        public_id=f"user_{user_id}",
        overwrite=True,
        resource_type="image",
    )
    return result["secure_url"]
