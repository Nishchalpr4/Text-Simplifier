import os
import uuid
from fastapi import UploadFile, HTTPException

# Allowed image MIME types
ALLOWED_TYPES = ["image/jpeg", "image/png", "image/jpg"]

# Maximum file size: 5 MB
MAX_SIZE = 5 * 1024 * 1024  # 5,242,880 bytes

UPLOAD_DIR = "uploads"


async def validate_and_save(file: UploadFile) -> str:
    """
    Validate the uploaded file type and size, then save it to the uploads/ directory.
    Returns the saved file path.
    """
    # Validate file type
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: {file.content_type}. Allowed types: JPEG, PNG."
        )

    # Read file contents
    contents = await file.read()

    # Validate file size
    if len(contents) > MAX_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is 5MB. Your file: {len(contents) / (1024 * 1024):.2f}MB."
        )

    # Ensure uploads directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Generate unique filename preserving extension
    ext = os.path.splitext(file.filename)[1] if file.filename else ".jpg"
    filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Save file
    with open(file_path, "wb") as f:
        f.write(contents)

    return file_path


def cleanup(path: str):
    """
    Delete the file at the given path. Silently ignores if file doesn't exist.
    """
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
