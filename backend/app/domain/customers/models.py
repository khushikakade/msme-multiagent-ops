"""Core domain model for customers."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from app.domain.orders.enums import ChannelSource


@dataclass
class Customer:
    """Represents a customer belonging to a specific business tenant."""

    business_id: UUID
    name: str
    phone: Optional[str] = None
    whatsapp_number: Optional[str] = None
    email: Optional[str] = None
    gstin: Optional[str] = None
    address: Optional[str] = None
    preferred_channel: Optional[ChannelSource] = None
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
