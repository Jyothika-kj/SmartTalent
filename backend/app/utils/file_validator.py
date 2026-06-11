import os
from fastapi import UploadFile, HTTPException, status


ALLOWED_RESUME_EXTENSIONS = {".pdf", ".docx", ".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


def get_file_extension(filename: str) -> str:
    return os.path.splitext(filename)[1].lower()


def validate_resume_file(file: UploadFile):
    extension = get_file_extension(file.filename)

    if extension not in ALLOWED_RESUME_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format: {extension}. Allowed formats are PDF, DOCX, JPG, JPEG, PNG."
        )

    return extension


def validate_file_size(file_size: int):
    if file_size > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds {MAX_FILE_SIZE_MB}MB limit."
        )