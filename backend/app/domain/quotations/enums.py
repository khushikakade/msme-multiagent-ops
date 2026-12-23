"""Enumerations for the quotations domain."""

from enum import Enum


class QuotationStatus(str, Enum):
    """Lifecycle states of a customer quotation."""

    DRAFT = "draft"
    SENT = "sent"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    EXPIRED = "expired"
