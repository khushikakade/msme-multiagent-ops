"""Pydantic v2 schemas for supplier input and output validation."""

import re
from datetime import datetime
from typing import Optional
from uuid import UUID

from app.domain.customers.rules import normalize_phone_number, validate_gstin
from app.domain.suppliers.rules import (
    validate_lead_time,
    validate_minimum_order_quantity,
    validate_supplier_name,
)
from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class SupplierCreate(BaseModel):
    """Input schema for creating a new supplier."""

    name: str = Field(
        ...,
        min_length=1,
        description="Name of the supplier or vendor.",
    )
    phone: Optional[str] = Field(
        default=None,
        description="Optional Indian mobile number (normalized to 10 digits).",
    )
    email: Optional[str] = Field(
        default=None,
        description="Optional supplier email address.",
    )
    gstin: Optional[str] = Field(
        default=None,
        description="Optional 15-character Indian GSTIN.",
    )
    address: Optional[str] = Field(
        default=None,
        description="Optional supplier warehouse or office address.",
    )
    lead_time_days: Optional[int] = Field(
        default=None,
        strict=True,
        description="Optional typical procurement lead time in days (>= 0).",
    )
    minimum_order_quantity: Optional[int] = Field(
        default=None,
        strict=True,
        description="Optional minimum order quantity (> 0).",
    )

    @field_validator("name")
    @classmethod
    def validate_and_strip_name(cls, value: str) -> str:
        """Strip whitespace and reject empty supplier names."""
        cleaned = value.strip()
        validate_supplier_name(cleaned)
        return cleaned

    @field_validator("phone", mode="before")
    @classmethod
    def validate_and_normalize_phone(
        cls, value: Optional[str]
    ) -> Optional[str]:
        """Convert empty strings to None and normalize Indian mobile numbers."""
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        if not isinstance(value, str):
            raise ValueError("Phone number must be a string.")
        return normalize_phone_number(value)

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, value: Optional[str]) -> Optional[str]:
        """Convert empty strings to None and validate basic email format."""
        if value is None or not value.strip():
            return None
        cleaned = value.strip()
        if not EMAIL_PATTERN.match(cleaned):
            raise ValueError("Invalid supplier email address format.")
        return cleaned

    @field_validator("gstin")
    @classmethod
    def validate_and_normalize_gstin(
        cls, value: Optional[str]
    ) -> Optional[str]:
        """Convert empty strings to None, validate GSTIN, and uppercase it."""
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            return None
        validate_gstin(cleaned)
        return cleaned.upper()

    @field_validator("lead_time_days", mode="before")
    @classmethod
    def validate_lead_time_days(
        cls, value: Optional[int]
    ) -> Optional[int]:
        """Reject booleans and validate lead time in days."""
        if value is None:
            return None
        if isinstance(value, bool):
            raise ValueError(
                "Supplier lead time must be an integer, not a boolean."
            )
        if isinstance(value, int):
            validate_lead_time(value)
        return value

    @field_validator("minimum_order_quantity", mode="before")
    @classmethod
    def validate_moq(cls, value: Optional[int]) -> Optional[int]:
        """Reject booleans and validate minimum order quantity."""
        if value is None:
            return None
        if isinstance(value, bool):
            raise ValueError(
                "Minimum order quantity must be an integer, not a boolean."
            )
        if isinstance(value, int):
            validate_minimum_order_quantity(value)
        return value


class SupplierResponse(BaseModel):
    """Response schema representing a supplier record."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(..., description="Unique identifier of the supplier.")
    business_id: UUID = Field(
        ...,
        description="Identifier of the business tenant owning this supplier.",
    )
    name: str = Field(..., description="Name of the supplier or vendor.")
    phone: Optional[str] = Field(
        default=None,
        description="Primary Indian mobile number.",
    )
    email: Optional[str] = Field(
        default=None,
        description="Supplier email address.",
    )
    gstin: Optional[str] = Field(
        default=None,
        description="15-character Indian GSTIN.",
    )
    address: Optional[str] = Field(
        default=None,
        description="Supplier warehouse or office address.",
    )
    lead_time_days: Optional[int] = Field(
        default=None,
        description="Typical procurement lead time in days.",
    )
    minimum_order_quantity: Optional[int] = Field(
        default=None,
        description="Minimum order quantity required by the supplier.",
    )
    created_at: datetime = Field(
        ...,
        description="UTC timestamp when the supplier was created.",
    )
