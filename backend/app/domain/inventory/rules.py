"""Pure Python business validation rules for inventory items."""

from decimal import Decimal
from uuid import UUID


def _validate_non_negative_decimal(value: Decimal, field_name: str) -> None:
    """Validate that value is a finite, non-negative Decimal (not bool/float)."""
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise ValueError(f"{field_name} must be a Decimal.")
    if not value.is_finite():
        raise ValueError(f"{field_name} must be a finite Decimal.")
    if value < Decimal("0"):
        raise ValueError(f"{field_name} cannot be negative.")


def validate_inventory_name(name: str) -> None:
    """Validate that the inventory item name is non-empty and not whitespace-only."""
    if not name or not name.strip():
        raise ValueError("Inventory item name cannot be empty or whitespace.")


def validate_inventory_unit(unit: str) -> None:
    """Validate that the inventory unit is non-empty and not whitespace-only."""
    if not unit or not unit.strip():
        raise ValueError("Inventory unit cannot be empty or whitespace.")


def validate_quantity(quantity: Decimal) -> None:
    """Validate that quantity is a finite, non-negative Decimal."""
    _validate_non_negative_decimal(quantity, "Quantity")


def validate_reorder_level(reorder_level: Decimal) -> None:
    """Validate that reorder_level is a finite, non-negative Decimal."""
    _validate_non_negative_decimal(reorder_level, "Reorder level")


def validate_unit_cost(unit_cost: Decimal | None) -> None:
    """Validate optional unit_cost (None or finite non-negative Decimal)."""
    if unit_cost is None:
        return
    _validate_non_negative_decimal(unit_cost, "Unit cost")


def validate_preferred_supplier_id(supplier_id: UUID | None) -> None:
    """Validate optional preferred_supplier_id (allows None, otherwise UUID)."""
    if supplier_id is None:
        return
    if not isinstance(supplier_id, UUID):
        raise ValueError("Preferred supplier ID must be a UUID.")
