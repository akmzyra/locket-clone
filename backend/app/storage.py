import io
import os
import uuid

from fastapi import HTTPException, UploadFile, status
from PIL import Image

from app.config import settings

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_DIMENSION = 1600


def ensure_upload_dir() -> str:
    path = settings.upload_dir
    os.makedirs(path, exist_ok=True)
    return path


def save_photo(file: UploadFile) -> str:
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Only JPEG, PNG, or WEBP images are allowed.",
        )

    raw = file.file.read()
    if len(raw) > 15 * 1024 * 1024:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Image must be under 15MB.")

    try:
        image = Image.open(io.BytesIO(raw))
        image = image.convert("RGB")
    except Exception:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Could not read image file.")

    image.thumbnail((MAX_DIMENSION, MAX_DIMENSION))

    upload_dir = ensure_upload_dir()
    filename = f"{uuid.uuid4().hex}.jpg"
    filepath = os.path.join(upload_dir, filename)
    image.save(filepath, "JPEG", quality=85)

    return filename


def photo_url(filename: str) -> str:
    return f"/uploads/{filename}"
