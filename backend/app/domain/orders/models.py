
"""Core domain models for customer orders."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from app.domain.orders.enums import ChannelSource, OrderStatus


@dataclass
class OrderItem:
    """Represents one product or variant in an order."""

    product_name: str
    quantity: int
    unit_price: Decimal
    variant: Optional[str] = None
    customization_details: Optional[str] = None
    id: UUID = field(default_factory=uuid4)

    @property
    def subtotal(self) -> Decimal:
        return self.unit_price * self.quantity


@dataclass
class Order:
    """Represents a customer's customised order."""

    business_id: UUID
    customer_id: UUID
    requested_delivery_date: datetime
    channel: ChannelSource
    items: list[OrderItem]

    id: UUID = field(default_factory=uuid4)
    status: OrderStatus = OrderStatus.ENQUIRY
    currency: str = "INR"
    notes: Optional[str] = None
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @property
    def total_amount(self) -> Decimal:
        return sum(
            (item.subtotal for item in self.items),
            Decimal("0.00")
        )
