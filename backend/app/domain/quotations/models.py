"""Core domain models for customer quotations."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from app.domain.quotations.enums import QuotationStatus


@dataclass
class QuotationItem:
    """Represents a single line item in a customer quotation."""

    description: str
    quantity: int
    unit_price: Decimal

    @property
    def subtotal(self) -> Decimal:
        """Return exact line-item subtotal without rounding."""
        return Decimal(self.quantity) * self.unit_price


@dataclass
class Quotation:
    """Represents a customer quotation with deterministic Decimal pricing."""

    business_id: UUID
    customer_id: UUID
    items: list[QuotationItem]
    valid_until: datetime

    order_id: Optional[UUID] = None
    discount_amount: Decimal = Decimal("0.00")
    gst_rate: Decimal = Decimal("0.18")
    estimated_cost: Optional[Decimal] = None
    status: QuotationStatus = QuotationStatus.DRAFT
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    notes: Optional[str] = None

    @property
    def subtotal(self) -> Decimal:
        """Return sum of all item subtotals."""
        return sum(
            (item.subtotal for item in self.items),
            Decimal("0.00"),
        )

    @property
    def taxable_amount(self) -> Decimal:
        """Return subtotal minus discount_amount."""
        return self.subtotal - self.discount_amount

    @property
    def tax_amount(self) -> Decimal:
        """Return taxable_amount multiplied by gst_rate."""
        return self.taxable_amount * self.gst_rate

    @property
    def total_amount(self) -> Decimal:
        """Return taxable_amount plus tax_amount."""
        return self.taxable_amount + self.tax_amount

    @property
    def gross_profit(self) -> Optional[Decimal]:
        """Return taxable_amount minus estimated_cost, or None if cost unset."""
        if self.estimated_cost is None:
            return None
        return self.taxable_amount - self.estimated_cost

    @property
    def margin_percentage(self) -> Optional[Decimal]:
        """Return gross_profit as a percentage of taxable_amount, or None."""
        if self.estimated_cost is None or self.taxable_amount == Decimal("0"):
            return None
        return (self.gross_profit / self.taxable_amount) * Decimal("100")
