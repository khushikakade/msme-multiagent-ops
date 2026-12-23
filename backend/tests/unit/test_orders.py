"""Unit tests for order domain business rules."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

import pytest
from app.domain.orders.enums import ChannelSource, OrderStatus
from app.domain.orders.models import Order, OrderItem
from app.domain.orders.rules import (
    calculate_order_total,
    validate_delivery_date,
    validate_order_items,
    validate_status_transition,
)
from app.domain.orders.schemas import OrderCreate, OrderItemCreate, OrderResponse


def test_validate_order_items_accepts_valid_items() -> None:
    """Valid items with positive quantities and non-negative prices pass."""
    items = [
        OrderItem(
            product_name="Custom Cotton T-Shirt",
            quantity=10,
            unit_price=Decimal("349.50"),
            variant="M - Black",
        ),
        OrderItem(
            product_name="Gift Box Packaging",
            quantity=10,
            unit_price=Decimal("0.00"),
        ),
    ]
    validate_order_items(items)


def test_validate_order_items_rejects_empty_list() -> None:
    """An empty item list raises ValueError."""
    with pytest.raises(ValueError, match="at least one item"):
        validate_order_items([])


@pytest.mark.parametrize("invalid_qty", [0, -1, -25])
def test_validate_order_items_rejects_non_positive_quantity(
    invalid_qty: int,
) -> None:
    """Zero or negative quantities raise ValueError."""
    items = [
        OrderItem(
            product_name="Custom Mug",
            quantity=invalid_qty,
            unit_price=Decimal("199.00"),
        )
    ]
    with pytest.raises(ValueError, match="positive quantity"):
        validate_order_items(items)


def test_validate_order_items_rejects_negative_unit_price() -> None:
    """Negative unit prices raise ValueError."""
    items = [
        OrderItem(
            product_name="Custom Tote Bag",
            quantity=5,
            unit_price=Decimal("-10.00"),
        )
    ]
    with pytest.raises(ValueError, match="negative unit price"):
        validate_order_items(items)


def test_validate_delivery_date_accepts_future_utc_datetime() -> None:
    """A future timezone-aware datetime passes validation."""
    future_date = datetime.now(timezone.utc) + timedelta(days=5)
    validate_delivery_date(future_date)


def test_validate_delivery_date_rejects_past_datetime() -> None:
    """A past timezone-aware datetime raises ValueError."""
    past_date = datetime.now(timezone.utc) - timedelta(minutes=5)
    with pytest.raises(ValueError, match="earlier than current UTC time"):
        validate_delivery_date(past_date)


def test_validate_delivery_date_rejects_naive_datetime() -> None:
    """A timezone-naive datetime raises ValueError."""
    naive_date = datetime.now() + timedelta(days=2)
    with pytest.raises(ValueError, match="timezone-aware"):
        validate_delivery_date(naive_date)


def test_calculate_order_total_multiple_items_exact_decimal() -> None:
    """Order total is computed with exact Decimal arithmetic."""
    items = [
        OrderItem(
            product_name="Custom Hoodie",
            quantity=3,
            unit_price=Decimal("799.33"),
        ),
        OrderItem(
            product_name="Screen Print Setup",
            quantity=1,
            unit_price=Decimal("250.01"),
        ),
    ]
    total = calculate_order_total(items)
    assert isinstance(total, Decimal)
    assert total == Decimal("2648.00")


def test_calculate_order_total_empty_list_returns_zero_decimal() -> None:
    """An empty item list returns Decimal('0.00')."""
    total = calculate_order_total([])
    assert isinstance(total, Decimal)
    assert total == Decimal("0.00")


@pytest.mark.parametrize(
    ("current_status", "new_status"),
    [
        (OrderStatus.ENQUIRY, OrderStatus.QUOTED),
        (OrderStatus.ENQUIRY, OrderStatus.CANCELLED),
        (OrderStatus.QUOTED, OrderStatus.CONFIRMED),
        (OrderStatus.QUOTED, OrderStatus.CANCELLED),
        (OrderStatus.CONFIRMED, OrderStatus.IN_PRODUCTION),
        (OrderStatus.CONFIRMED, OrderStatus.CANCELLED),
        (OrderStatus.IN_PRODUCTION, OrderStatus.READY_FOR_DISPATCH),
        (OrderStatus.IN_PRODUCTION, OrderStatus.CANCELLED),
        (OrderStatus.READY_FOR_DISPATCH, OrderStatus.DISPATCHED),
        (OrderStatus.DISPATCHED, OrderStatus.DELIVERED),
    ],
)
def test_validate_status_transition_allowed(
    current_status: OrderStatus,
    new_status: OrderStatus,
) -> None:
    """All permitted lifecycle transitions succeed."""
    validate_status_transition(current_status, new_status)


@pytest.mark.parametrize(
    ("current_status", "new_status"),
    [
        (OrderStatus.ENQUIRY, OrderStatus.CONFIRMED),
        (OrderStatus.ENQUIRY, OrderStatus.DELIVERED),
        (OrderStatus.QUOTED, OrderStatus.IN_PRODUCTION),
        (OrderStatus.CONFIRMED, OrderStatus.DISPATCHED),
        (OrderStatus.READY_FOR_DISPATCH, OrderStatus.CANCELLED),
        (OrderStatus.DISPATCHED, OrderStatus.CANCELLED),
    ],
)
def test_validate_status_transition_invalid(
    current_status: OrderStatus,
    new_status: OrderStatus,
) -> None:
    """Disallowed lifecycle transitions raise ValueError."""
    with pytest.raises(ValueError, match="Invalid order status transition"):
        validate_status_transition(current_status, new_status)


@pytest.mark.parametrize("target_status", list(OrderStatus))
def test_delivered_is_terminal_state(target_status: OrderStatus) -> None:
    """DELIVERED cannot transition to any status."""
    with pytest.raises(ValueError, match="Invalid order status transition"):
        validate_status_transition(OrderStatus.DELIVERED, target_status)


@pytest.mark.parametrize("target_status", list(OrderStatus))
def test_cancelled_is_terminal_state(target_status: OrderStatus) -> None:
    """CANCELLED cannot transition to any status."""
    with pytest.raises(ValueError, match="Invalid order status transition"):
        validate_status_transition(OrderStatus.CANCELLED, target_status)


def test_order_response_includes_business_id_and_fields() -> None:
    """OrderResponse serializes business_id and all Order fields."""
    business_id = uuid4()
    customer_id = uuid4()
    delivery_date = datetime.now(timezone.utc) + timedelta(days=7)
    order = Order(
        business_id=business_id,
        customer_id=customer_id,
        requested_delivery_date=delivery_date,
        channel=ChannelSource.WHATSAPP,
        items=[
            OrderItem(
                product_name="Custom Cotton T-Shirt",
                quantity=2,
                unit_price=Decimal("499.50"),
                variant="L - Navy",
            )
        ],
        notes="Urgent event order",
    )

    response = OrderResponse.model_validate(order)

    assert response.id == order.id
    assert response.business_id == business_id
    assert response.customer_id == customer_id
    assert response.requested_delivery_date == delivery_date
    assert response.channel == ChannelSource.WHATSAPP
    assert response.status == OrderStatus.ENQUIRY
    assert response.currency == "INR"
    assert response.notes == "Urgent event order"
    assert response.created_at == order.created_at
    assert response.total_amount == Decimal("999.00")
    assert len(response.items) == 1
    assert response.items[0].subtotal == Decimal("999.00")


def test_order_create_ignores_client_supplied_business_id() -> None:
    """OrderCreate does not expose or accept business_id as a schema field."""
    order_create = OrderCreate(
        customer_id=uuid4(),
        requested_delivery_date=datetime.now(timezone.utc) + timedelta(days=3),
        channel=ChannelSource.INSTAGRAM,
        items=[
            OrderItemCreate(
                product_name="Custom Mug",
                quantity=5,
                unit_price=Decimal("200.00"),
            )
        ],
        business_id=uuid4(),  # type: ignore[call-arg]
    )

    assert "business_id" not in OrderCreate.model_fields
    assert not hasattr(order_create, "business_id")
