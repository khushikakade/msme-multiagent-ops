"""Pure Python business validation rules for customer orders."""

from collections.abc import Sequence
from datetime import datetime, timezone
from decimal import Decimal

from app.domain.orders.enums import OrderStatus
from app.domain.orders.models import OrderItem

ALLOWED_STATUS_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.ENQUIRY: {OrderStatus.QUOTED, OrderStatus.CANCELLED},
    OrderStatus.QUOTED: {OrderStatus.CONFIRMED, OrderStatus.CANCELLED},
    OrderStatus.CONFIRMED: {OrderStatus.IN_PRODUCTION, OrderStatus.CANCELLED},
    OrderStatus.IN_PRODUCTION: {
        OrderStatus.READY_FOR_DISPATCH,
        OrderStatus.CANCELLED,
    },
    OrderStatus.READY_FOR_DISPATCH: {OrderStatus.DISPATCHED},
    OrderStatus.DISPATCHED: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
}


def validate_order_items(items: Sequence[OrderItem]) -> None:
    """Validate that an order has at least one item with valid quantity and price."""
    if not items:
        raise ValueError("Order must contain at least one item.")

    for index, item in enumerate(items, start=1):
        if item.quantity <= 0:
            raise ValueError(
                f"Item {index} ('{item.product_name}') must have a positive quantity."
            )
        if item.unit_price < Decimal("0"):
            raise ValueError(
                f"Item {index} ('{item.product_name}') cannot have a "
                "negative unit price."
            )


def validate_delivery_date(delivery_date: datetime) -> None:
    """Validate that delivery_date is timezone-aware and not in the past."""
    if delivery_date.tzinfo is None or delivery_date.utcoffset() is None:
        raise ValueError("Requested delivery date must be timezone-aware.")

    if delivery_date.astimezone(timezone.utc) < datetime.now(timezone.utc):
        raise ValueError(
            "Requested delivery date cannot be earlier than current UTC time."
        )


def calculate_order_total(items: Sequence[OrderItem]) -> Decimal:
    """Calculate the total order amount from item subtotals using Decimal."""
    if not items:
        return Decimal("0.00")

    return sum((item.subtotal for item in items), Decimal("0.00"))


def validate_status_transition(
    current_status: OrderStatus,
    new_status: OrderStatus,
) -> None:
    """Validate that transitioning from current_status to new_status is permitted."""
    allowed_next = ALLOWED_STATUS_TRANSITIONS.get(current_status, set())
    if new_status not in allowed_next:
        raise ValueError(
            f"Invalid order status transition from '{current_status.value}' "
            f"to '{new_status.value}'."
        )
