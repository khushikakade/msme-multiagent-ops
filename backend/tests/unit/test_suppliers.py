"""Unit tests for supplier domain models, rules, and schemas."""

from datetime import timezone
from uuid import UUID, uuid4

import pytest
from app.domain.suppliers.models import Supplier
from app.domain.suppliers.rules import (
    validate_lead_time,
    validate_minimum_order_quantity,
    validate_supplier_contact,
    validate_supplier_gstin,
    validate_supplier_name,
)
from app.domain.suppliers.schemas import SupplierCreate, SupplierResponse
from pydantic import ValidationError

# ---------------------------------------------------------------------------
# 1. Supplier dataclass tests
# ---------------------------------------------------------------------------


def test_supplier_model_defaults_and_auto_fields() -> None:
    """Supplier auto-generates UUID and UTC timestamp, with optional fields None."""
    business_id = uuid4()
    supplier = Supplier(business_id=business_id, name="Tiruppur Cotton Mills")

    assert isinstance(supplier.id, UUID)
    assert supplier.business_id == business_id
    assert supplier.name == "Tiruppur Cotton Mills"
    assert supplier.phone is None
    assert supplier.email is None
    assert supplier.gstin is None
    assert supplier.address is None
    assert supplier.lead_time_days is None
    assert supplier.minimum_order_quantity is None
    assert supplier.created_at.tzinfo == timezone.utc


def test_supplier_model_requires_business_id_and_name() -> None:
    """Supplier raises TypeError when business_id or name is omitted."""
    with pytest.raises(TypeError):
        Supplier(name="Tiruppur Cotton Mills")  # type: ignore[call-arg]

    with pytest.raises(TypeError):
        Supplier(business_id=uuid4())  # type: ignore[call-arg]


# ---------------------------------------------------------------------------
# 2. Supplier validation rules tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("bad_name", ["", "   ", "\t\n"])
def test_validate_supplier_name_rejects_empty_or_whitespace(
    bad_name: str,
) -> None:
    """Empty or whitespace-only supplier names raise ValueError."""
    with pytest.raises(ValueError, match="cannot be empty"):
        validate_supplier_name(bad_name)


@pytest.mark.parametrize("valid_lead", [None, 0, 7])
def test_validate_lead_time_valid(valid_lead: int | None) -> None:
    """None, zero, and positive lead times pass."""
    validate_lead_time(valid_lead)


@pytest.mark.parametrize("invalid_lead", [-1, -10, True, False])
def test_validate_lead_time_invalid(invalid_lead: int | bool) -> None:
    """Negative lead times and booleans raise ValueError."""
    with pytest.raises(ValueError):
        validate_lead_time(invalid_lead)


@pytest.mark.parametrize("valid_moq", [None, 1, 50])
def test_validate_minimum_order_quantity_valid(valid_moq: int | None) -> None:
    """None and positive integers pass MOQ validation."""
    validate_minimum_order_quantity(valid_moq)


@pytest.mark.parametrize("invalid_moq", [0, -5, True, False])
def test_validate_minimum_order_quantity_invalid(
    invalid_moq: int | bool,
) -> None:
    """Zero, negative integers, and booleans raise ValueError."""
    with pytest.raises(ValueError):
        validate_minimum_order_quantity(invalid_moq)


def test_validate_supplier_contact_valid_and_optional() -> None:
    """Optional contact fields accept None, empty strings, and valid values."""
    validate_supplier_contact(None, None)
    validate_supplier_contact("   ", "   ")
    validate_supplier_contact("+91 98765-43210", "vendor@example.com")


def test_validate_supplier_contact_invalid_phone_or_email() -> None:
    """Invalid phone or email raises ValueError."""
    with pytest.raises(ValueError, match="Invalid Indian mobile number"):
        validate_supplier_contact("12345", None)

    with pytest.raises(ValueError, match="Invalid supplier email"):
        validate_supplier_contact(None, "bad-email")


def test_validate_supplier_gstin() -> None:
    """Valid/optional GSTINs pass and invalid GSTINs raise ValueError."""
    validate_supplier_gstin(None)
    validate_supplier_gstin("27AAPFU0939F1ZV")
    with pytest.raises(ValueError, match="Invalid GSTIN format"):
        validate_supplier_gstin("INVALID_GSTIN")


# ---------------------------------------------------------------------------
# 3. SupplierCreate schema tests
# ---------------------------------------------------------------------------


def test_supplier_create_minimal_name_only() -> None:
    """SupplierCreate succeeds with only a required name."""
    supplier = SupplierCreate(name="  Jaipur Block Prints  ")
    assert supplier.name == "Jaipur Block Prints"
    assert supplier.phone is None
    assert supplier.email is None
    assert supplier.gstin is None
    assert supplier.address is None
    assert supplier.lead_time_days is None
    assert supplier.minimum_order_quantity is None


@pytest.mark.parametrize("bad_name", ["", "   ", "\n"])
def test_supplier_create_rejects_empty_names(bad_name: str) -> None:
    """SupplierCreate rejects empty or whitespace-only names."""
    with pytest.raises(ValidationError):
        SupplierCreate(name=bad_name)


def test_supplier_create_phone_and_email_normalization() -> None:
    """Phone is normalized, email is trimmed, and empty values become None."""
    supplier = SupplierCreate(
        name="Vendor A",
        phone="(+91) 98765 43210",
        email="  sales@vendora.in  ",
        address="Plot 4, Industrial Area",
    )
    assert supplier.phone == "9876543210"
    assert supplier.email == "sales@vendora.in"
    assert supplier.address == "Plot 4, Industrial Area"

    empty_contact = SupplierCreate(name="Vendor B", phone="  ", email="  ")
    assert empty_contact.phone is None
    assert empty_contact.email is None


def test_supplier_create_invalid_email_rejected() -> None:
    """Invalid email raises ValidationError."""
    with pytest.raises(ValidationError):
        SupplierCreate(name="Vendor", email="not-an-email")


def test_supplier_create_gstin_normalization_and_validation() -> None:
    """GSTIN is trimmed and uppercased; empty becomes None; invalid raises."""
    supplier = SupplierCreate(name="Vendor", gstin="  27aapfu0939f1zv  ")
    assert supplier.gstin == "27AAPFU0939F1ZV"

    empty_gstin = SupplierCreate(name="Vendor", gstin="   ")
    assert empty_gstin.gstin is None

    with pytest.raises(ValidationError):
        SupplierCreate(name="Vendor", gstin="BAD123")


def test_supplier_create_lead_time_and_moq_valid() -> None:
    """lead_time_days and minimum_order_quantity accept None and valid ints."""
    supplier = SupplierCreate(
        name="Vendor",
        lead_time_days=0,
        minimum_order_quantity=25,
    )
    assert supplier.lead_time_days == 0
    assert supplier.minimum_order_quantity == 25


@pytest.mark.parametrize(
    "bad_lead",
    [-1, True, False, 3.5, "5"],
)
def test_supplier_create_rejects_invalid_lead_time(
    bad_lead: object,
) -> None:
    """Negative ints, booleans, floats, and numeric strings are rejected."""
    with pytest.raises(ValidationError):
        SupplierCreate(name="Vendor", lead_time_days=bad_lead)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "bad_moq",
    [0, -10, True, False, 2.5, "10"],
)
def test_supplier_create_rejects_invalid_moq(bad_moq: object) -> None:
    """Zero, negative ints, booleans, floats, and numeric strings are rejected."""
    with pytest.raises(ValidationError):
        SupplierCreate(name="Vendor", minimum_order_quantity=bad_moq)  # type: ignore[arg-type]


def test_supplier_create_omits_server_managed_fields() -> None:
    """business_id, id, and created_at are not declared on SupplierCreate."""
    for field_name in ("business_id", "id", "created_at"):
        assert field_name not in SupplierCreate.model_fields


# ---------------------------------------------------------------------------
# 4. SupplierResponse schema tests
# ---------------------------------------------------------------------------


def test_supplier_response_from_dataclass() -> None:
    """SupplierResponse serializes all fields from a Supplier dataclass."""
    business_id = uuid4()
    supplier = Supplier(
        business_id=business_id,
        name="Tiruppur Cotton Mills",
        phone="9876543210",
        email="orders@tiruppurmills.in",
        gstin="33AAPFU0939F1Z1",
        address="Tiruppur, Tamil Nadu",
        lead_time_days=5,
        minimum_order_quantity=50,
    )

    response = SupplierResponse.model_validate(supplier)

    assert response.id == supplier.id
    assert response.business_id == business_id
    assert response.name == "Tiruppur Cotton Mills"
    assert response.phone == "9876543210"
    assert response.email == "orders@tiruppurmills.in"
    assert response.gstin == "33AAPFU0939F1Z1"
    assert response.address == "Tiruppur, Tamil Nadu"
    assert response.lead_time_days == 5
    assert response.minimum_order_quantity == 50
    assert response.created_at == supplier.created_at
