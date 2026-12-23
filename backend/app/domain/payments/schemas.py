"""Pydantic v2 schemas for payment input and output validation."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from app.domain.payments.enums import PaymentStatus
from pydantic import BaseModel, ConfigDict, Field


class PaymentCreate(BaseModel):
    """Input schema for recording a payment."""

    order_id: UUID
    total_due: Decimal = Field(..., ge=Decimal("0"))
    amount_paid: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    currency: str = Field(default="INR", min_length=3, max_length=3)
    reference_id: Optional[str] = None


class PaymentResponse(BaseModel):
    """Response schema representing a payment record."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    business_id: UUID
    order_id: UUID
    total_due: Decimal
    amount_paid: Decimal
    balance_remaining: Decimal
    currency: str
    status: PaymentStatus
    reference_id: Optional[str] = None
    created_at: datetime
