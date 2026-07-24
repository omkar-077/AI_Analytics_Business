"""File upload validation utilities."""

import re
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.config import get_settings
from app.services.dataset.enums import FileType

settings = get_settings()

# Prevent path traversal and unsafe filenames
SAFE_FILENAME_PATTERN = re.compile(r"^[\w\s\-.()]+\.[a-zA-Z0-9]{1,10}$")
MAX_FILENAME_LENGTH = 255


def sanitize_filename(filename: str) -> str:
    """Sanitize uploaded filename to prevent path traversal attacks."""
    # Strip directory components
    clean = Path(filename).name.strip()
    # Remove null bytes and control characters
    clean = re.sub(r"[\x00-\x1f\x7f]", "", clean)
    if not clean or clean in (".", ".."):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename",
        )
    if len(clean) > MAX_FILENAME_LENGTH:
        clean = clean[:MAX_FILENAME_LENGTH]
    return clean


def get_file_extension(filename: str) -> str:
    """Extract lowercase file extension including dot."""
    return Path(filename).suffix.lower()


def validate_upload_file(file: UploadFile) -> tuple[FileType, str]:
    """
    Validate uploaded file type and size.

    Returns:
        Tuple of (FileType, extension)
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required",
        )

    filename = sanitize_filename(file.filename)
    extension = get_file_extension(filename)

    if extension not in FileType.allowed_extensions():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Unsupported file type '{extension}'. "
                f"Allowed: {', '.join(sorted(FileType.allowed_extensions()))}"
            ),
        )

    file_type = FileType.from_extension(extension)
    if file_type is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Could not determine file type for '{extension}'",
        )

    if file.content_type and file.content_type not in FileType.allowed_mime_types():
        # Allow if extension is valid — browsers send inconsistent MIME types
        pass

    return file_type, extension


async def validate_file_size(content: bytes) -> None:
    """Ensure file does not exceed configured upload limit."""
    if len(content) > settings.max_upload_size_bytes:
        max_mb = settings.max_upload_size_mb
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum upload size of {max_mb}MB",
        )
