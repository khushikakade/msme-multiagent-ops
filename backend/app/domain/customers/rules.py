"""Pure Python validation rules for customer data."""

import re

INDIAN_MOBILE_PATTERN = re.compile(r"^[6-9]\d{9}$")
INDIAN_GSTIN_PATTERN = re.compile(
    r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$"
)


def normalize_phone_number(phone: str) -> str:
    """Normalize an Indian mobile number to its 10-digit form.

    Removes spaces, hyphens, and parentheses, and strips an optional
    '+91' country code prefix before validating against Indian mobile
    numbering rules (10 digits starting with 6, 7, 8, or 9).
    """
    cleaned = re.sub(r"[\s\-()]", "", phone)
    if cleaned.startswith("+91"):
        cleaned = cleaned[3:]

    if not INDIAN_MOBILE_PATTERN.match(cleaned):
        raise ValueError(
            "Invalid Indian mobile number. Expected 10 digits starting with 6-9, "
            "optionally prefixed with '+91'."
        )

    return cleaned


def validate_gstin(gstin: str | None) -> None:
    """Validate an Indian GSTIN against the standard 15-character format.

    Allows None or an empty string. Normalizes input to uppercase before
    checking the format.
    """
    if not gstin or not gstin.strip():
        return

    normalized = gstin.strip().upper()
    if not INDIAN_GSTIN_PATTERN.match(normalized):
        raise ValueError(
            "Invalid GSTIN format. Expected a 15-character Indian GSTIN."
        )
