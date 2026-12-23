"""Enumerations for the payments domain."""

from enum import Enum


class PaymentStatus(str, Enum):
    """Lifecycle states of a customer or supplier payment."""

    PENDING = "pending"
    PARTIAL = "partial"
    PAID = "paid"
    OVERDUE = "overdue"
    REFUNDED = "refunded"
