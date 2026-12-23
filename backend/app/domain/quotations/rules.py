"""Pure Python business validation and rounding rules for quotations."""

from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal

from app.domain.quotations.enums import QuotationStatus
from app.domain.quotations.models import QuotationItem

TWO_PLACES = Decimal("0.01")

ALLOWED_QUOTATION_TRANSITIONS: dict[
    QuotationStatus, set[QuotationStatus]
] = {
    QuotationStatus.DRAFT: {
        QuotationStatus.SENT,
        QuotationStatus.EXPIRED,
    },
    QuotationStatus.SENT: {
        QuotationStatus.ACCEPTED,
        QuotationStatus.REJECTED,
        QuotationStatus.EXPIRED,
    },
    QuotationStatus.ACCEPTED: set(),
    QuotationStatus.REJECTED: set(),
    QuotationStatus.EXPIRED: set(),
}


def round_inr(amount: Decimal) -> Decimal:
    """Round a Decimal amount to 2 decimal places using ROUND_HALF_UP."""
    return amount.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def validate_quotation_items(items: list[QuotationItem]) -> None:
    """Validate that a quotation has at least one valid line item."""
    if not items:
        raise ValueError("Quotation must contain at least one item.")
    for idx, item in enumerate(items, start=1):
        if not item.description or not item.description.strip():
            raise ValueError(f"Item {idx} description cannot be empty.")
        if item.quantity <= 0:
            raise ValueError(f"Item {idx} quantity must be positive.")
        if item.unit_price < Decimal("0"):
            raise ValueError(f"Item {idx} unit_price cannot be negative.")


def validate_quotation_validity(valid_until: datetime) -> None:
    """Validate that valid_until is timezone-aware and in the future."""
    if valid_until.tzinfo is None or valid_until.utcoffset() is None:
        raise ValueError("valid_until must be a timezone-aware datetime.")
    if valid_until.astimezone(timezone.utc) <= datetime.now(timezone.utc):
        raise ValueError("valid_until must be in the future.")


def validate_quotation_status_transition(
    current: QuotationStatus,
    new: QuotationStatus,
) -> None:
    """Validate quotation lifecycle transitions."""
    if current == new:
        raise ValueError(
            f"Cannot transition quotation to the same status '{current.value}'."
        )
    if new not in ALLOWED_QUOTATION_TRANSITIONS.get(current, set()):
        raise ValueError(
            f"Invalid quotation status transition from '{current.value}' "
            f"to '{new.value}'."
        )
