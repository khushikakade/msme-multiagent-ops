"""Unit tests for customer domain models, rules, and schemas."""

from datetime import timezone
from uuid import UUID, uuid4

import pytest
from app.domain.customers.models import Customer
from app.domain.customers.rules import normalize_phone_number, validate_gstin
from app.domain.customers.schemas import CustomerCreate, CustomerResponse
from app.domain.orders.enums import ChannelSource
from pydantic import ValidationError

# ---------------------------------------------------------------------------
# 1. Customer model tests
# ---------------------------------------------------------------------------


def test_customer_model_defaults_and_auto_fields() -> None:
    """Customer auto-generates UUID and UTC timestamp, with optional fields None."""
    business_id = uuid4()
    customer = Customer(business_id=business_id, name="DwiSakhi Merch")

    assert isinstance(customer.id, UUID)
    assert customer.business_id == business_id
    assert customer.name == "DwiSakhi Merch"
    assert customer.phone is None
    assert customer.whatsapp_number is None
    assert customer.email is None
    assert customer.gstin is None
    assert customer.address is None
    assert customer.preferred_channel is None
    assert customer.created_at.tzinfo == timezone.utc


def test_customer_model_requires_business_id() -> None:
    """Customer raises TypeError when business_id is omitted."""
    with pytest.raises(TypeError):
        Customer(name="DwiSakhi Merch")  # type: ignore[call-arg]


# ---------------------------------------------------------------------------
# 2. Phone number rules tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw_phone", "expected"),
    [
        ("9876543210", "9876543210"),
        ("+919876543210", "9876543210"),
        ("+91 98765-43210", "9876543210"),
        ("(+91) 987-654-3210", "9876543210"),
        ("6123456789", "6123456789"),
    ],
)
def test_normalize_phone_number_valid(raw_phone: str, expected: str) -> None:
    """Valid Indian mobile numbers normalize to 10 digits."""
    assert normalize_phone_number(raw_phone) == expected


@pytest.mark.parametrize(
    "invalid_phone",
    [
        "987654321",       # too short
        "98765432101",     # too long
        "5876543210",      # invalid starting digit (< 6)
        "1234567890",      # invalid starting digit
        "98765abc10",      # alphabetic characters
        "",                # empty string
        "   ",             # whitespace only
    ],
)
def test_normalize_phone_number_invalid(invalid_phone: str) -> None:
    """Invalid phone numbers raise ValueError."""
    with pytest.raises(ValueError, match="Invalid Indian mobile number"):
        normalize_phone_number(invalid_phone)


# ---------------------------------------------------------------------------
# 3. GSTIN rules tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "valid_gstin",
    [
        "27AAPFU0939F1ZV",
        "27aapfu0939f1zv",  # lowercase normalized to uppercase
        None,
        "",
        "   ",
    ],
)
def test_validate_gstin_valid_and_optional(valid_gstin: str | None) -> None:
    """Valid GSTINs (including lowercase) and empty/None values pass."""
    validate_gstin(valid_gstin)


@pytest.mark.parametrize(
    "invalid_gstin",
    [
        "27AAPFU0939F1Z",    # invalid length (14 chars)
        "27AAPFU0939F1ZV1",  # invalid length (16 chars)
        "27AAPFU0939F1Z@",   # invalid special character
        "AAAAPFU0939F1ZV",   # invalid structure (letters in state code)
        "27AAPFU0939F1AV",   # invalid structure (missing 'Z' at index 13)
    ],
)
def test_validate_gstin_invalid(invalid_gstin: str) -> None:
    """Invalid GSTIN values raise ValueError."""
    with pytest.raises(ValueError, match="Invalid GSTIN format"):
        validate_gstin(invalid_gstin)


# ---------------------------------------------------------------------------
# 4. CustomerCreate schema tests
# ---------------------------------------------------------------------------


def test_customer_create_valid_full_payload() -> None:
    """CustomerCreate accepts valid data and normalizes phone, WhatsApp, and GSTIN."""
    customer = CustomerCreate(
        name="  Khushi Crafts  ",
        phone="+91 98765-43210",
        whatsapp_number="(+91) 91234 56789",
        email="khushi@example.com",
        gstin="27aapfu0939f1zv",
        address="12 MG Road, Pune",
        preferred_channel=ChannelSource.WHATSAPP,
    )
    assert customer.name == "Khushi Crafts"
    assert customer.phone == "9876543210"
    assert customer.whatsapp_number == "9123456789"
    assert customer.email == "khushi@example.com"
    assert customer.gstin == "27AAPFU0939F1ZV"
    assert customer.preferred_channel == ChannelSource.WHATSAPP


def test_customer_create_missing_name_rejected() -> None:
    """Missing name raises ValidationError."""
    with pytest.raises(ValidationError):
        CustomerCreate()  # type: ignore[call-arg]


@pytest.mark.parametrize("bad_name", ["", "   ", "\t\n"])
def test_customer_create_empty_or_whitespace_name_rejected(
    bad_name: str,
) -> None:
    """Empty or whitespace-only names raise ValidationError."""
    with pytest.raises(ValidationError):
        CustomerCreate(name=bad_name)


@pytest.mark.parametrize("invalid_phone", ["1234567890", "abc", "98765"])
def test_customer_create_invalid_phone_rejected(invalid_phone: str) -> None:
    """Invalid phone or WhatsApp numbers raise ValidationError."""
    with pytest.raises(ValidationError):
        CustomerCreate(name="Khushi", phone=invalid_phone)

    with pytest.raises(ValidationError):
        CustomerCreate(name="Khushi", whatsapp_number=invalid_phone)


def test_customer_create_email_validation() -> None:
    """Valid email passes and invalid email raises ValidationError."""
    valid = CustomerCreate(name="Khushi", email="  khushi@example.com  ")
    assert valid.email == "khushi@example.com"

    with pytest.raises(ValidationError):
        CustomerCreate(name="Khushi", email="not-an-email")


def test_customer_create_gstin_validation() -> None:
    """Invalid GSTIN raises ValidationError."""
    with pytest.raises(ValidationError):
        CustomerCreate(name="Khushi", gstin="INVALID123")


def test_customer_create_invalid_preferred_channel_rejected() -> None:
    """Invalid preferred_channel raises ValidationError."""
    with pytest.raises(ValidationError):
        CustomerCreate(
            name="Khushi",
            preferred_channel="telegram",  # type: ignore[arg-type]
        )


# ---------------------------------------------------------------------------
# 5. CustomerResponse schema tests
# ---------------------------------------------------------------------------


def test_customer_response_from_dataclass() -> None:
    """CustomerResponse serializes all fields from a Customer dataclass."""
    business_id = uuid4()
    customer = Customer(
        business_id=business_id,
        name="DwiSakhi Merch",
        phone="9876543210",
        whatsapp_number="9876543210",
        email="orders@dwisakhi.in",
        gstin="27AAPFU0939F1ZV",
        address="Bengaluru, Karnataka",
        preferred_channel=ChannelSource.INSTAGRAM,
    )

    response = CustomerResponse.model_validate(customer)

    assert response.id == customer.id
    assert response.business_id == business_id
    assert response.name == "DwiSakhi Merch"
    assert response.phone == "9876543210"
    assert response.whatsapp_number == "9876543210"
    assert response.email == "orders@dwisakhi.in"
    assert response.gstin == "27AAPFU0939F1ZV"
    assert response.address == "Bengaluru, Karnataka"
    assert response.preferred_channel == ChannelSource.INSTAGRAM
    assert response.created_at == customer.created_at
