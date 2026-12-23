"""Unit tests for payments domain models and rules."""

from decimal import Decimal
from uuid import uuid4

from app.domain.payments.enums import PaymentStatus
from app.domain.payments.models import Payment
from app.domain.payments.rules import (
    calculate_advance_amount,
    determine_payment_status,
)


def test_payment_balance_and_advance_calculation() -> None:
    """Payment balance and 50% advance use exact Decimal arithmetic."""
    payment = Payment(
        business_id=uuid4(),
        order_id=uuid4(),
        total_due=Decimal("1000.00"),
        amount_paid=Decimal("500.00"),
    )
    assert payment.balance_remaining == Decimal("500.00")
    assert calculate_advance_amount(Decimal("1000.00")) == Decimal("500.00")
    assert (
        determine_payment_status(Decimal("1000.00"), Decimal("0.00"))
        == PaymentStatus.PENDING
    )
    assert (
        determine_payment_status(Decimal("1000.00"), Decimal("500.00"))
        == PaymentStatus.PARTIAL
    )
    assert (
        determine_payment_status(Decimal("1000.00"), Decimal("1000.00"))
        == PaymentStatus.PAID
    )
