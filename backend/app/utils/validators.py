import re
from werkzeug.utils import secure_filename
from flask import current_app


def validate_mobile(mobile: str) -> bool:
    if not mobile:
        return False
    cleaned = re.sub(r"[\s\-+]", "", str(mobile).strip())
    return bool(re.fullmatch(r"(91)?[6-9]\d{9}", cleaned))


def normalize_mobile(mobile: str) -> str:
    cleaned = re.sub(r"[\s\-+]", "", str(mobile).strip())
    if len(cleaned) == 12 and cleaned.startswith("91"):
        cleaned = cleaned[2:]
    return cleaned


def validate_email(email: str) -> bool:
    if not email:
        return True  # optional unless required by caller
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()))


def parse_positive_float(value, field_name: str):
    try:
        num = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid number.")
    if num <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")
    return round(num, 2)


def parse_positive_int(value, field_name: str):
    try:
        num = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid integer.")
    if num <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")
    return num


def allowed_file(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    allowed = current_app.config.get("ALLOWED_EXTENSIONS", {"png", "jpg", "jpeg", "webp"})
    return ext in allowed


def safe_filename(filename: str) -> str:
    return secure_filename(filename or "upload.jpg")
