"""Core domain model for order payments."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from app.domain.payments.enums import PaymentStatus


@dataclass
class Payment:
    """Represents a payment record tied to an order and business tenant."""

    business_id: UUID
    order_id: UUID
    total_due: Decimal
    amount_paid: Decimal = Decimal("0.00")
    currency: str = "INR"
    status: PaymentStatus = PaymentStatus.PENDING
    reference_id: Optional[str] = None
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @property
    def balance_remaining(self) -> Decimal:
        """Return remaining unpaid balance."""
        return self.total_due - self.amount_paid
