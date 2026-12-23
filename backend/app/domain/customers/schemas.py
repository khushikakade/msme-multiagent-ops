"""Pydantic v2 schemas for customer input and output validation."""

import re
from datetime import datetime
from typing import Optional
from uuid import UUID

from app.domain.customers.rules import normalize_phone_number, validate_gstin
from app.domain.orders.enums import ChannelSource
from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class CustomerCreate(BaseModel):
    """Input schema for creating a new customer."""

    name: str = Field(
        ...,
        min_length=1,
        description="Full name or business name of the customer.",
    )
    phone: Optional[str] = Field(
        default=None,
        description="Optional Indian mobile number (normalized to 10 digits).",
    )
    whatsapp_number: Optional[str] = Field(
        default=None,
        description="Optional WhatsApp mobile number (normalized to 10 digits).",
    )
    email: Optional[str] = Field(
        default=None,
        description="Optional customer email address.",
    )
    gstin: Optional[str] = Field(
        default=None,
        description="Optional 15-character Indian GSTIN.",
    )
    address: Optional[str] = Field(
        default=None,
        description="Optional delivery or billing address.",
    )
    preferred_channel: Optional[ChannelSource] = Field(
        default=None,
        description="Optional preferred communication channel.",
    )

    @field_validator("name")
    @classmethod
    def validate_non_empty_name(cls, value: str) -> str:
        """Strip whitespace and reject empty customer names."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Customer name cannot be empty or whitespace.")
        return cleaned

    @field_validator("phone", "whatsapp_number", mode="before")
    @classmethod
    def validate_and_normalize_phone(
        cls, value: Optional[str]
    ) -> Optional[str]:
        """Normalize Indian mobile numbers before storing."""
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        if not isinstance(value, str):
            raise ValueError("Phone number must be a string.")
        return normalize_phone_number(value)

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, value: Optional[str]) -> Optional[str]:
        """Validate basic email format when provided."""
        if value is None or not value.strip():
            return None
        cleaned = value.strip()
        if not EMAIL_PATTERN.match(cleaned):
            raise ValueError("Invalid email address format.")
        return cleaned

    @field_validator("gstin")
    @classmethod
    def validate_and_normalize_gstin(
        cls, value: Optional[str]
    ) -> Optional[str]:
        """Validate GSTIN format and normalize to uppercase when provided."""
        if value is None or not value.strip():
            return None
        validate_gstin(value)
        return value.strip().upper()


class CustomerResponse(BaseModel):
    """Response schema representing a customer record."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(..., description="Unique identifier of the customer.")
    business_id: UUID = Field(
        ...,
        description="Identifier of the business tenant owning this customer.",
    )
    name: str = Field(..., description="Full name or business name.")
    phone: Optional[str] = Field(
        default=None,
        description="Primary Indian mobile number.",
    )
    whatsapp_number: Optional[str] = Field(
        default=None,
        description="WhatsApp mobile number.",
    )
    email: Optional[str] = Field(
        default=None,
        description="Customer email address.",
    )
    gstin: Optional[str] = Field(
        default=None,
        description="15-character Indian GSTIN.",
    )
    address: Optional[str] = Field(
        default=None,
        description="Delivery or billing address.",
    )
    preferred_channel: Optional[ChannelSource] = Field(
        default=None,
        description="Preferred communication channel.",
    )
    created_at: datetime = Field(
        ...,
        description="UTC timestamp when the customer was created.",
    )
