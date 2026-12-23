"""Unit tests for inventory domain models, rules, and schemas."""

from datetime import timezone
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from app.domain.inventory.models import InventoryItem
from app.domain.inventory.rules import (
    validate_inventory_name,
    validate_inventory_unit,
    validate_preferred_supplier_id,
    validate_quantity,
    validate_reorder_level,
    validate_unit_cost,
)
from app.domain.inventory.schemas import (
    InventoryItemCreate,
    InventoryItemResponse,
)
from pydantic import ValidationError

# ---------------------------------------------------------------------------
# 1. InventoryItem dataclass tests
# ---------------------------------------------------------------------------


def test_inventory_item_defaults_and_auto_fields() -> None:
    """InventoryItem auto-generates UUID and UTC timestamp, preserving Decimals."""
    business_id = uuid4()
    item = InventoryItem(
        business_id=business_id,
        name="180 GSM Cotton Blank",
        unit="pieces",
        quantity_on_hand=Decimal("120.00"),
        reorder_level=Decimal("30.00"),
    )

    assert isinstance(item.id, UUID)
    assert item.business_id == business_id
    assert item.name == "180 GSM Cotton Blank"
    assert item.unit == "pieces"
    assert item.quantity_on_hand == Decimal("120.00")
    assert item.reorder_level == Decimal("30.00")
    assert item.unit_cost is None
    assert item.preferred_supplier_id is None
    assert item.created_at.tzinfo == timezone.utc


def test_inventory_item_requires_mandatory_fields() -> None:
    """InventoryItem raises TypeError when required fields are omitted."""
    with pytest.raises(TypeError):
        InventoryItem(  # type: ignore[call-arg]
            name="Cotton Blank",
            unit="pieces",
            quantity_on_hand=Decimal("10"),
            reorder_level=Decimal("2"),
        )


# ---------------------------------------------------------------------------
# 2. Inventory validation rules tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("bad_text", ["", "   ", "\t\n"])
def test_validate_inventory_name_and_unit_reject_empty(bad_text: str) -> None:
    """Empty or whitespace-only names and units raise ValueError."""
    with pytest.raises(ValueError, match="cannot be empty"):
        validate_inventory_name(bad_text)

    with pytest.raises(ValueError, match="cannot be empty"):
        validate_inventory_unit(bad_text)


@pytest.mark.parametrize("valid_dec", [Decimal("0"), Decimal("15.75")])
def test_validate_quantity_and_reorder_level_valid(valid_dec: Decimal) -> None:
    """Zero and positive finite Decimals pass quantity and reorder validation."""
    validate_quantity(valid_dec)
    validate_reorder_level(valid_dec)


@pytest.mark.parametrize(
    "invalid_num",
    [
        Decimal("-0.01"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
        10.5,
        10,
        True,
        False,
    ],
)
def test_validate_quantity_and_reorder_level_invalid(
    invalid_num: object,
) -> None:
    """Negative, NaN, Infinity, float, int, and bool inputs raise ValueError."""
    with pytest.raises(ValueError):
        validate_quantity(invalid_num)  # type: ignore[arg-type]

    with pytest.raises(ValueError):
        validate_reorder_level(invalid_num)  # type: ignore[arg-type]


def test_validate_unit_cost_optional_and_invalid() -> None:
    """unit_cost allows None and >= 0 Decimals, rejecting invalid values."""
    validate_unit_cost(None)
    validate_unit_cost(Decimal("0.00"))
    validate_unit_cost(Decimal("245.50"))

    with pytest.raises(ValueError):
        validate_unit_cost(Decimal("-1.00"))

    with pytest.raises(ValueError):
        validate_unit_cost(100.0)  # type: ignore[arg-type]


def test_validate_preferred_supplier_id() -> None:
    """preferred_supplier_id allows None and UUID, rejecting non-UUIDs."""
    validate_preferred_supplier_id(None)
    validate_preferred_supplier_id(uuid4())

    with pytest.raises(ValueError, match="must be a UUID"):
        validate_preferred_supplier_id(str(uuid4()))  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# 3. InventoryItemCreate schema tests
# ---------------------------------------------------------------------------


def test_inventory_item_create_valid_and_trimmed() -> None:
    """InventoryItemCreate trims name/unit and accepts valid Decimals and UUID."""
    supplier_id = uuid4()
    item = InventoryItemCreate(
        name="  Canvas Tote Fabric  ",
        unit="  metres  ",
        quantity_on_hand=Decimal("50.5"),
        reorder_level=Decimal("10.0"),
        unit_cost=Decimal("180.00"),
        preferred_supplier_id=supplier_id,
    )

    assert item.name == "Canvas Tote Fabric"
    assert item.unit == "metres"
    assert item.quantity_on_hand == Decimal("50.5")
    assert item.reorder_level == Decimal("10.0")
    assert item.unit_cost == Decimal("180.00")
    assert item.preferred_supplier_id == supplier_id


def test_inventory_item_create_zero_and_none_optionals() -> None:
    """Zero Decimals and None optional fields are accepted."""
    item = InventoryItemCreate(
        name="Packaging Box",
        unit="pieces",
        quantity_on_hand=Decimal("0"),
        reorder_level=Decimal("0"),
        unit_cost=None,
        preferred_supplier_id=None,
    )
    assert item.quantity_on_hand == Decimal("0")
    assert item.reorder_level == Decimal("0")
    assert item.unit_cost is None
    assert item.preferred_supplier_id is None


@pytest.mark.parametrize("bad_text", ["", "   "])
def test_inventory_item_create_rejects_empty_name_or_unit(
    bad_text: str,
) -> None:
    """Empty or whitespace-only name or unit raises ValidationError."""
    with pytest.raises(ValidationError):
        InventoryItemCreate(
            name=bad_text,
            unit="pieces",
            quantity_on_hand=Decimal("1"),
            reorder_level=Decimal("1"),
        )

    with pytest.raises(ValidationError):
        InventoryItemCreate(
            name="Box",
            unit=bad_text,
            quantity_on_hand=Decimal("1"),
            reorder_level=Decimal("1"),
        )


@pytest.mark.parametrize(
    "bad_numeric",
    [
        10.5,
        10,
        "10.5",
        True,
        False,
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
        Decimal("-1"),
    ],
)
def test_inventory_item_create_rejects_invalid_decimals(
    bad_numeric: object,
) -> None:
    """Decimal fields reject floats, ints, strings, bools, NaN, Inf, and < 0."""
    with pytest.raises(ValidationError):
        InventoryItemCreate(
            name="Ink",
            unit="litres",
            quantity_on_hand=bad_numeric,  # type: ignore[arg-type]
            reorder_level=Decimal("1"),
        )

    with pytest.raises(ValidationError):
        InventoryItemCreate(
            name="Ink",
            unit="litres",
            quantity_on_hand=Decimal("1"),
            reorder_level=bad_numeric,  # type: ignore[arg-type]
        )

    with pytest.raises(ValidationError):
        InventoryItemCreate(
            name="Ink",
            unit="litres",
            quantity_on_hand=Decimal("1"),
            reorder_level=Decimal("1"),
            unit_cost=bad_numeric,  # type: ignore[arg-type]
        )


@pytest.mark.parametrize(
    "bad_supplier_id",
    [str(uuid4()), 123, True, False],
)
def test_inventory_item_create_rejects_non_uuid_supplier_id(
    bad_supplier_id: object,
) -> None:
    """preferred_supplier_id rejects strings, ints, and booleans."""
    with pytest.raises(ValidationError):
        InventoryItemCreate(
            name="Ink",
            unit="litres",
            quantity_on_hand=Decimal("5"),
            reorder_level=Decimal("1"),
            preferred_supplier_id=bad_supplier_id,  # type: ignore[arg-type]
        )


def test_inventory_item_create_omits_server_managed_fields() -> None:
    """business_id, id, and created_at are not declared on InventoryItemCreate."""
    for field_name in ("business_id", "id", "created_at"):
        assert field_name not in InventoryItemCreate.model_fields


# ---------------------------------------------------------------------------
# 4. InventoryItemResponse schema tests
# ---------------------------------------------------------------------------


def test_inventory_item_response_from_dataclass() -> None:
    """InventoryItemResponse serializes all fields from InventoryItem."""
    business_id = uuid4()
    supplier_id = uuid4()
    item = InventoryItem(
        business_id=business_id,
        name="180 GSM Cotton Blank",
        unit="pieces",
        quantity_on_hand=Decimal("250.00"),
        reorder_level=Decimal("50.00"),
        unit_cost=Decimal("195.00"),
        preferred_supplier_id=supplier_id,
    )

    response = InventoryItemResponse.model_validate(item)

    assert response.id == item.id
    assert response.business_id == business_id
    assert response.name == "180 GSM Cotton Blank"
    assert response.unit == "pieces"
    assert response.quantity_on_hand == Decimal("250.00")
    assert response.reorder_level == Decimal("50.00")
    assert response.unit_cost == Decimal("195.00")
    assert response.preferred_supplier_id == supplier_id
    assert response.created_at == item.created_at
