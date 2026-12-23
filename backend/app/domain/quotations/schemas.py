"""Pydantic v2 schemas for quotation input and output validation."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from app.domain.quotations.enums import QuotationStatus
from app.domain.quotations.rules import validate_quotation_validity
from pydantic import BaseModel, ConfigDict, Field, field_validator


class QuotationItemCreate(BaseModel):
    """Input schema for a quotation line item."""

    description: str = Field(..., min_length=1)
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(..., ge=Decimal("0"))


class QuotationCreate(BaseModel):
    """Input schema for creating a customer quotation."""

    customer_id: UUID
    order_id: Optional[UUID] = None
    items: list[QuotationItemCreate] = Field(..., min_length=1)
    valid_until: datetime
    discount_amount: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    gst_rate: Decimal = Field(
        default=Decimal("0.18"), ge=Decimal("0"), le=Decimal("1")
    )
    estimated_cost: Optional[Decimal] = Field(default=None, ge=Decimal("0"))
    notes: Optional[str] = None

    @field_validator("valid_until")
    @classmethod
    def check_valid_until(cls, value: datetime) -> datetime:
        """Ensure valid_until is timezone-aware and in the future."""
        validate_quotation_validity(value)
        return value


class QuotationItemResponse(BaseModel):
    """Response schema for a quotation line item."""

    model_config = ConfigDict(from_attributes=True)

    description: str
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


class QuotationResponse(BaseModel):
    """Response schema for a customer quotation."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    business_id: UUID
    customer_id: UUID
    order_id: Optional[UUID] = None
    items: list[QuotationItemResponse]
    valid_until: datetime
    discount_amount: Decimal
    gst_rate: Decimal
    estimated_cost: Optional[Decimal] = None
    status: QuotationStatus
    subtotal: Decimal
    taxable_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    gross_profit: Optional[Decimal] = None
    margin_percentage: Optional[Decimal] = None
    notes: Optional[str] = None
    created_at: datetime
