"""Input validation and sanitization helpers."""

from __future__ import annotations

import html
import re
from typing import Literal

from utils.errors import ValidationError

ThemeMode = Literal["dark", "light"]

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def require_non_empty(value: str, field_name: str, max_length: int = 200) -> str:
    """Validate that a string field is non-empty and within ``max_length``."""
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must be a text value.")
    cleaned = value.strip()
    if not cleaned:
        raise ValidationError(f"{field_name} cannot be empty.")
    if len(cleaned) > max_length:
        raise ValidationError(f"{field_name} cannot exceed {max_length} characters.")
    return cleaned


def validate_theme(theme: str) -> ThemeMode:
    """Validate and normalize a theme identifier to ``'dark'`` or ``'light'``."""
    if not isinstance(theme, str):
        raise ValidationError("Theme must be 'dark' or 'light'.")
    normalized = theme.strip().lower()
    if normalized not in ("dark", "light"):
        raise ValidationError(f"Unsupported theme '{theme}'. Expected 'dark' or 'light'.")
    return normalized  # type: ignore[return-value]


def validate_positive_int(
    value: int,
    field_name: str,
    minimum: int = 1,
    maximum: int = 10_000,
) -> int:
    """Validate an integer falls inside an inclusive ``[minimum, maximum]`` range."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError(f"{field_name} must be an integer.")
    if value < minimum or value > maximum:
        raise ValidationError(
            f"{field_name} must be between {minimum} and {maximum}."
        )
    return value


def sanitize_html_text(value: object) -> str:
    """Escape arbitrary values before embedding inside custom HTML components."""
    return html.escape(str(value), quote=True)


def validate_email(email: str) -> str:
    """Validate and normalize an email address."""
    cleaned = require_non_empty(email, "Email", max_length=254).lower()
    if not _EMAIL_RE.match(cleaned):
        raise ValidationError("Enter a valid email address (for example, name@company.com).")
    return cleaned


def validate_password_strength(password: str, min_length: int = 8) -> str:
    """Validate minimum password length without logging or echoing the secret."""
    if not isinstance(password, str) or len(password) < min_length:
        raise ValidationError(f"Password must be at least {min_length} characters long.")
    return password
