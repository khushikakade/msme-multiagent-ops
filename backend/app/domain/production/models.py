"""Core domain model for production jobs."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from app.domain.production.enums import ProductionStatus


@dataclass
class ProductionJob:
    """Represents a production job scheduled for a customer order."""

    business_id: UUID
    order_id: UUID
    planned_start_at: datetime
    planned_completion_at: datetime
    id: UUID = field(default_factory=uuid4)
    status: ProductionStatus = ProductionStatus.PLANNED
    actual_started_at: Optional[datetime] = None
    actual_completed_at: Optional[datetime] = None
    notes: Optional[str] = None
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
