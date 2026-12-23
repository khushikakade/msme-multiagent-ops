"""Pure Python business validation rules for suppliers."""

import re

from app.domain.customers.rules import normalize_phone_number, validate_gstin

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_supplier_name(name: str) -> None:
    """Validate that the supplier name is non-empty and not whitespace-only."""
    if not name or not name.strip():
        raise ValueError("Supplier name cannot be empty or whitespace.")


def validate_lead_time(lead_time_days: int | None) -> None:
    """Validate supplier lead time in days (allows None or zero, rejects negative)."""
    if lead_time_days is None:
        return
    if isinstance(lead_time_days, bool):
        raise ValueError("Supplier lead time must be an integer, not a boolean.")
    if lead_time_days < 0:
        raise ValueError("Supplier lead time cannot be negative.")


def validate_minimum_order_quantity(quantity: int | None) -> None:
    """Validate supplier minimum order quantity (allows None, requires > 0)."""
    if quantity is None:
        return
    if isinstance(quantity, bool):
        raise ValueError(
            "Minimum order quantity must be an integer, not a boolean."
        )
    if quantity <= 0:
        raise ValueError("Minimum order quantity must be a positive integer.")


def validate_supplier_contact(phone: str | None, email: str | None) -> None:
    """Validate optional supplier phone and email contact fields."""
    if phone is not None and phone.strip():
        normalize_phone_number(phone)

    if email is not None and email.strip():
        if not EMAIL_PATTERN.match(email.strip()):
            raise ValueError("Invalid supplier email address format.")


def validate_supplier_gstin(gstin: str | None) -> None:
    """Validate supplier GSTIN format by reusing customer GSTIN rules."""
    validate_gstin(gstin)
