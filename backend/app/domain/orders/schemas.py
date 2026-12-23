"""Pydantic v2 schemas for order input and output validation."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from app.domain.orders.enums import ChannelSource, OrderStatus
from pydantic import BaseModel, ConfigDict, Field


class OrderItemCreate(BaseModel):
    """Input schema for creating an order line item."""

    product_name: str = Field(
        ...,
        min_length=1,
        description="Name of the custom or made-to-order product.",
    )
    quantity: int = Field(
        ...,
        gt=0,
        description="Number of units ordered; must be a positive integer.",
    )
    unit_price: Decimal = Field(
        ...,
        ge=Decimal("0"),
        description="Unit price in the order currency; must be non-negative.",
    )
    variant: Optional[str] = Field(
        default=None,
        description="Optional product variant such as size, colour, or fabric.",
    )
    customization_details: Optional[str] = Field(
        default=None,
        description="Optional customisation instructions for this item.",
    )


class OrderCreate(BaseModel):
    """Input schema for creating a new customer order."""

    customer_id: UUID = Field(
        ...,
        description="Unique identifier of the customer placing the order.",
    )
    requested_delivery_date: datetime = Field(
        ...,
        description="Target delivery date and time requested by the customer.",
    )
    channel: ChannelSource = Field(
        ...,
        description="Channel through which the order enquiry was received.",
    )
    items: list[OrderItemCreate] = Field(
        ...,
        min_length=1,
        description="List of ordered items; at least one item is required.",
    )
    currency: str = Field(
        default="INR",
        min_length=3,
        max_length=3,
        description="ISO 4217 currency code, defaulting to INR.",
    )
    notes: Optional[str] = Field(
        default=None,
        description="Optional internal or customer-facing order notes.",
    )


class OrderItemResponse(BaseModel):
    """Response schema representing an order line item."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(..., description="Unique identifier of the order item.")
    product_name: str = Field(..., description="Name of the ordered product.")
    quantity: int = Field(..., description="Number of units ordered.")
    unit_price: Decimal = Field(..., description="Unit price of the product.")
    variant: Optional[str] = Field(
        default=None,
        description="Product variant such as size, colour, or fabric.",
    )
    customization_details: Optional[str] = Field(
        default=None,
        description="Customisation instructions for this item.",
    )
    subtotal: Decimal = Field(
        ...,
        description="Computed line-item subtotal (unit_price * quantity).",
    )


class OrderResponse(BaseModel):
    """Response schema representing a customer order."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(..., description="Unique identifier of the order.")
    business_id: UUID = Field(
        ...,
        description="Identifier of the business tenant owning this order.",
    )
    customer_id: UUID = Field(
        ...,
        description="Unique identifier of the customer.",
    )
    requested_delivery_date: datetime = Field(
        ...,
        description="Target delivery date and time requested by the customer.",
    )
    channel: ChannelSource = Field(
        ...,
        description="Channel through which the order was received.",
    )
    items: list[OrderItemResponse] = Field(
        ...,
        description="Line items included in the order.",
    )
    status: OrderStatus = Field(
        ...,
        description="Current lifecycle status of the order.",
    )
    currency: str = Field(
        ...,
        description="ISO 4217 currency code for the order.",
    )
    notes: Optional[str] = Field(
        default=None,
        description="Optional order notes.",
    )
    created_at: datetime = Field(
        ...,
        description="UTC timestamp when the order was created.",
    )
    total_amount: Decimal = Field(
        ...,
        description="Computed total order amount across all line items.",
    )
