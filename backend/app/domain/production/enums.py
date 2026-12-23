"""Enumerations for the production domain."""

from enum import Enum


class ProductionStatus(str, Enum):
    """Lifecycle states of a production task."""

    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    ON_HOLD = "on_hold"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
