"""Core domain model for inventory items and raw materials."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class InventoryItem:
    """Represents an inventory item or material owned by a business tenant."""

    business_id: UUID
    name: str
    unit: str
    quantity_on_hand: Decimal
    reorder_level: Decimal
    unit_cost: Optional[Decimal] = None
    preferred_supplier_id: Optional[UUID] = None
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
