"""Pure Python business validation rules for production jobs."""

from datetime import datetime, timezone

from app.domain.production.enums import ProductionStatus

ALLOWED_PRODUCTION_TRANSITIONS: dict[
    ProductionStatus, set[ProductionStatus]
] = {
    ProductionStatus.PLANNED: {
        ProductionStatus.IN_PROGRESS,
        ProductionStatus.CANCELLED,
    },
    ProductionStatus.IN_PROGRESS: {
        ProductionStatus.ON_HOLD,
        ProductionStatus.COMPLETED,
        ProductionStatus.CANCELLED,
    },
    ProductionStatus.ON_HOLD: {
        ProductionStatus.IN_PROGRESS,
        ProductionStatus.CANCELLED,
    },
    ProductionStatus.COMPLETED: set(),
    ProductionStatus.CANCELLED: set(),
}


def validate_production_datetime(value: datetime, field_name: str) -> None:
    """Validate that value is a timezone-aware datetime with a valid UTC offset."""
    if not isinstance(value, datetime):
        raise ValueError(f"{field_name} must be a datetime instance.")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must be a timezone-aware datetime.")


def validate_planned_dates(start: datetime, completion: datetime) -> None:
    """Validate planned start and completion timestamps (completion > start)."""
    validate_production_datetime(start, "planned_start_at")
    validate_production_datetime(completion, "planned_completion_at")

    if completion.astimezone(timezone.utc) <= start.astimezone(timezone.utc):
        raise ValueError(
            "planned_completion_at must be strictly later than planned_start_at."
        )


def validate_actual_dates(
    start: datetime | None,
    completion: datetime | None,
) -> None:
    """Validate optional actual start and completion timestamps."""
    if start is not None:
        validate_production_datetime(start, "actual_started_at")
    if completion is not None:
        validate_production_datetime(completion, "actual_completed_at")

    if start is not None and completion is not None:
        if completion.astimezone(timezone.utc) < start.astimezone(timezone.utc):
            raise ValueError(
                "actual_completed_at cannot precede actual_started_at."
            )


def validate_production_notes(notes: str | None) -> None:
    """Validate optional production notes (allows None, rejects blank strings)."""
    if notes is None:
        return
    if not notes.strip():
        raise ValueError("Production notes cannot be empty or whitespace.")


def validate_production_status_transition(
    current: ProductionStatus,
    new: ProductionStatus,
) -> None:
    """Validate that transitioning from current to new ProductionStatus is allowed."""
    if not isinstance(current, ProductionStatus):
        raise ValueError("current status must be a ProductionStatus instance.")
    if not isinstance(new, ProductionStatus):
        raise ValueError("new status must be a ProductionStatus instance.")
    if current == new:
        raise ValueError(
            f"Cannot transition production status to the same state "
            f"'{current.value}'."
        )

    allowed_next = ALLOWED_PRODUCTION_TRANSITIONS.get(current, set())
    if new not in allowed_next:
        raise ValueError(
            f"Invalid production status transition from '{current.value}' "
            f"to '{new.value}'."
        )
