"""Pydantic v2 schemas for inventory item input and output validation."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from app.domain.inventory.rules import (
    validate_inventory_name,
    validate_inventory_unit,
    validate_preferred_supplier_id,
    validate_quantity,
    validate_reorder_level,
    validate_unit_cost,
)
from pydantic import BaseModel, ConfigDict, Field, field_validator


class InventoryItemCreate(BaseModel):
    """Input schema for creating a new inventory item."""

    name: str = Field(
        ...,
        min_length=1,
        description="Name of the inventory item or raw material.",
    )
    unit: str = Field(
        ...,
        min_length=1,
        description="Unit of measurement (e.g., pieces, metres, kg).",
    )
    quantity_on_hand: Decimal = Field(
        ...,
        description="Current stock quantity as a finite, non-negative Decimal.",
    )
    reorder_level: Decimal = Field(
        ...,
        description="Minimum stock threshold as a finite, non-negative Decimal.",
    )
    unit_cost: Optional[Decimal] = Field(
        default=None,
        description="Optional cost per unit as a finite, non-negative Decimal.",
    )
    preferred_supplier_id: Optional[UUID] = Field(
        default=None,
        description="Optional UUID of the preferred supplier.",
    )

    @field_validator("name")
    @classmethod
    def validate_and_strip_name(cls, value: str) -> str:
        """Strip whitespace and validate the inventory item name."""
        cleaned = value.strip()
        validate_inventory_name(cleaned)
        return cleaned

    @field_validator("unit")
    @classmethod
    def validate_and_strip_unit(cls, value: str) -> str:
        """Strip whitespace and validate the inventory unit."""
        cleaned = value.strip()
        validate_inventory_unit(cleaned)
        return cleaned

    @field_validator("quantity_on_hand", mode="before")
    @classmethod
    def validate_quantity_on_hand(cls, value: Decimal) -> Decimal:
        """Require an actual finite, non-negative Decimal (no float/int/str/bool)."""
        validate_quantity(value)
        return value

    @field_validator("reorder_level", mode="before")
    @classmethod
    def validate_reorder_threshold(cls, value: Decimal) -> Decimal:
        """Require an actual finite, non-negative Decimal (no float/int/str/bool)."""
        validate_reorder_level(value)
        return value

    @field_validator("unit_cost", mode="before")
    @classmethod
    def validate_optional_unit_cost(
        cls, value: Optional[Decimal]
    ) -> Optional[Decimal]:
        """Allow None or an actual finite, non-negative Decimal."""
        validate_unit_cost(value)
        return value

    @field_validator("preferred_supplier_id", mode="before")
    @classmethod
    def validate_supplier_uuid(
        cls, value: Optional[UUID]
    ) -> Optional[UUID]:
        """Validate optional preferred supplier UUID."""
        validate_preferred_supplier_id(value)
        return value


class InventoryItemResponse(BaseModel):
    """Response schema representing an inventory item."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(..., description="Unique identifier of the inventory item.")
    business_id: UUID = Field(
        ...,
        description="Identifier of the business tenant owning this item.",
    )
    name: str = Field(..., description="Name of the inventory item.")
    unit: str = Field(..., description="Unit of measurement.")
    quantity_on_hand: Decimal = Field(
        ...,
        description="Current stock quantity.",
    )
    reorder_level: Decimal = Field(
        ...,
        description="Minimum stock threshold before reordering.",
    )
    unit_cost: Optional[Decimal] = Field(
        default=None,
        description="Cost per unit.",
    )
    preferred_supplier_id: Optional[UUID] = Field(
        default=None,
        description="UUID of the preferred supplier.",
    )
    created_at: datetime = Field(
        ...,
        description="UTC timestamp when the inventory item was created.",
    )
