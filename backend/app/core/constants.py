"""Application-wide constants for currency, precision, and business rules."""

from decimal import Decimal

DEFAULT_CURRENCY = "INR"
DECIMAL_PLACES = Decimal("0.01")
DEFAULT_GST_RATE = Decimal("0.18")
DEFAULT_ADVANCE_RATIO = Decimal("0.50")
