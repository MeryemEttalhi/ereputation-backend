import re

# ──────────────────────────────────────────────
# Shared validation functions — used across all DTOs
# Called inside Pydantic @field_validator methods
# ──────────────────────────────────────────────

_NAME_REGEX = re.compile(r"^[a-zA-ZÀ-ÿ\s'\-]+$")
_PHONE_REGEX = re.compile(r"^\+[1-9]\d{7,14}$")          # E.164 : +33612345678
_PASSWORD_UPPER = re.compile(r"[A-Z]")
_PASSWORD_LOWER = re.compile(r"[a-z]")
_PASSWORD_DIGIT = re.compile(r"\d")
_PASSWORD_SPECIAL = re.compile(r"[!@#$%^&*()\-_=+\[\]{};:'\",.<>?/\\|`~]")


def validate_name(value: str) -> str:
    """
    Accepts letters (including accented), spaces, hyphens, apostrophes.
    Rejects digits and special characters.
    """
    stripped = value.strip()
    if not stripped:
        raise ValueError("This field cannot be empty or whitespace only")
    if not _NAME_REGEX.match(stripped):
        raise ValueError("Only letters, spaces, hyphens and apostrophes are allowed")
    return stripped


def validate_phone(value: str) -> str:
    """
    Enforces E.164 international format : +[country_code][number]
    Examples : +33612345678, +212661234567, +14155552671
    """
    if not _PHONE_REGEX.match(value):
        raise ValueError(
            "Phone must be in international format: +[country code][number] "
            "(e.g. +33612345678)"
        )
    return value


def validate_password_strength(value: str) -> str:
    """
    Enforces strong password policy :
    - At least 8 characters
    - At least one uppercase letter (A-Z)
    - At least one lowercase letter (a-z)
    - At least one digit (0-9)
    - At least one special character
    """
    errors = []
    if len(value) < 8:
        errors.append("at least 8 characters")
    if not _PASSWORD_UPPER.search(value):
        errors.append("at least one uppercase letter")
    if not _PASSWORD_LOWER.search(value):
        errors.append("at least one lowercase letter")
    if not _PASSWORD_DIGIT.search(value):
        errors.append("at least one digit")
    if not _PASSWORD_SPECIAL.search(value):
        errors.append("at least one special character (!@#$%...)")
    if errors:
        raise ValueError("Password must contain " + ", ".join(errors))
    return value
