"""Enumerations for the orders domain."""

from enum import Enum


class OrderStatus(str, Enum):
    """Lifecycle states of a custom or made-to-order customer order."""

    ENQUIRY = "enquiry"
    QUOTED = "quoted"
    CONFIRMED = "confirmed"
    IN_PRODUCTION = "in_production"
    READY_FOR_DISPATCH = "ready_for_dispatch"
    DISPATCHED = "dispatched"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class ChannelSource(str, Enum):
    """Customer acquisition and communication channels."""

    WHATSAPP = "whatsapp"
    INSTAGRAM = "instagram"
    WEBSITE = "website"
    DIRECT = "direct"
