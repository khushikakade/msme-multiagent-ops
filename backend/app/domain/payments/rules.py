"""Deterministic financial rules for advance and balance payments."""

from decimal import ROUND_HALF_UP, Decimal

from app.core.constants import DEFAULT_ADVANCE_RATIO
from app.domain.payments.enums import PaymentStatus

TWO_PLACES = Decimal("0.01")


def calculate_advance_amount(
    total_amount: Decimal,
    advance_ratio: Decimal = DEFAULT_ADVANCE_RATIO,
) -> Decimal:
    """Calculate required advance payment using Decimal."""
    if total_amount < Decimal("0"):
        raise ValueError("total_amount cannot be negative.")
    if not (Decimal("0") <= advance_ratio <= Decimal("1")):
        raise ValueError("advance_ratio must be between 0 and 1.")
    return (total_amount * advance_ratio).quantize(
        TWO_PLACES, rounding=ROUND_HALF_UP
    )


def determine_payment_status(
    total_due: Decimal,
    amount_paid: Decimal,
) -> PaymentStatus:
    """Determine PaymentStatus from total_due and amount_paid."""
    if amount_paid < Decimal("0"):
        raise ValueError("amount_paid cannot be negative.")
    if amount_paid == Decimal("0"):
        return PaymentStatus.PENDING
    if amount_paid < total_due:
        return PaymentStatus.PARTIAL
    return PaymentStatus.PAID
