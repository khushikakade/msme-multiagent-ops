"""Unit tests for production domain enums, models, rules, and schemas."""

from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from app.domain.production.enums import ProductionStatus
from app.domain.production.models import ProductionJob
from app.domain.production.rules import (
    validate_actual_dates,
    validate_planned_dates,
    validate_production_datetime,
    validate_production_notes,
    validate_production_status_transition,
)
from app.domain.production.schemas import (
    ProductionJobCreate,
    ProductionJobResponse,
)
from pydantic import ValidationError


@pytest.fixture
def utc_now() -> datetime:
    """Return a fixed timezone-aware UTC datetime."""
    return datetime(2026, 12, 17, 10, 0, 0, tzinfo=timezone.utc)


# ---------------------------------------------------------------------------
# 1. ProductionStatus enum tests
# ---------------------------------------------------------------------------


def test_production_status_enum_values() -> None:
    """ProductionStatus defines all five expected lifecycle values."""
    assert {s.value for s in ProductionStatus} == {
        "planned",
        "in_progress",
        "on_hold",
        "completed",
        "cancelled",
    }


# ---------------------------------------------------------------------------
# 2. ProductionJob model tests
# ---------------------------------------------------------------------------


def test_production_job_defaults_and_unique_ids(utc_now: datetime) -> None:
    """ProductionJob auto-generates unique UUIDs, UTC timestamp, and PLANNED."""
    business_id = uuid4()
    order_id = uuid4()
    completion = utc_now + timedelta(days=2)

    job1 = ProductionJob(
        business_id=business_id,
        order_id=order_id,
        planned_start_at=utc_now,
        planned_completion_at=completion,
    )
    job2 = ProductionJob(
        business_id=business_id,
        order_id=order_id,
        planned_start_at=utc_now,
        planned_completion_at=completion,
    )

    assert isinstance(job1.id, UUID)
    assert job1.id != job2.id
    assert job1.status == ProductionStatus.PLANNED
    assert job1.actual_started_at is None
    assert job1.actual_completed_at is None
    assert job1.notes is None
    assert job1.created_at.tzinfo == timezone.utc


def test_production_job_requires_mandatory_fields(utc_now: datetime) -> None:
    """ProductionJob raises TypeError when required fields are omitted."""
    with pytest.raises(TypeError):
        ProductionJob(  # type: ignore[call-arg]
            order_id=uuid4(),
            planned_start_at=utc_now,
            planned_completion_at=utc_now + timedelta(hours=1),
        )


# ---------------------------------------------------------------------------
# 3. Production datetime rules tests
# ---------------------------------------------------------------------------


def test_validate_production_datetime_valid(utc_now: datetime) -> None:
    """Timezone-aware datetimes pass validation."""
    ist = timezone(timedelta(hours=5, minutes=30))
    validate_production_datetime(utc_now, "planned_start_at")
    validate_production_datetime(utc_now.astimezone(ist), "planned_start_at")


@pytest.mark.parametrize(
    "invalid_dt",
    ["2026-12-17T10:00:00Z", 12345, None, datetime(2026, 12, 17, 10, 0, 0)],
)
def test_validate_production_datetime_invalid(invalid_dt: object) -> None:
    """Non-datetime and naive datetime values raise ValueError."""
    with pytest.raises(ValueError):
        validate_production_datetime(invalid_dt, "planned_start_at")  # type: ignore[arg-type]


def test_validate_planned_dates_valid_and_invalid(utc_now: datetime) -> None:
    """Completion must be strictly later than start."""
    validate_planned_dates(utc_now, utc_now + timedelta(minutes=1))

    with pytest.raises(ValueError, match="strictly later"):
        validate_planned_dates(utc_now, utc_now)

    with pytest.raises(ValueError, match="strictly later"):
        validate_planned_dates(utc_now + timedelta(hours=1), utc_now)


def test_validate_actual_dates_valid_and_invalid(utc_now: datetime) -> None:
    """Actual completion cannot precede actual start."""
    validate_actual_dates(None, None)
    validate_actual_dates(utc_now, None)
    validate_actual_dates(None, utc_now)
    validate_actual_dates(utc_now, utc_now)
    validate_actual_dates(utc_now, utc_now + timedelta(hours=2))

    with pytest.raises(ValueError, match="cannot precede"):
        validate_actual_dates(utc_now + timedelta(hours=1), utc_now)


# ---------------------------------------------------------------------------
# 4. Production notes rules tests
# ---------------------------------------------------------------------------


def test_validate_production_notes() -> None:
    """None and non-empty notes pass; empty or whitespace notes fail."""
    validate_production_notes(None)
    validate_production_notes("Use 180 GSM cotton blanks")

    for blank in ("", "   ", "\t\n"):
        with pytest.raises(ValueError, match="cannot be empty"):
            validate_production_notes(blank)


# ---------------------------------------------------------------------------
# 5. Production status transition tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("current", "new"),
    [
        (ProductionStatus.PLANNED, ProductionStatus.IN_PROGRESS),
        (ProductionStatus.PLANNED, ProductionStatus.CANCELLED),
        (ProductionStatus.IN_PROGRESS, ProductionStatus.ON_HOLD),
        (ProductionStatus.IN_PROGRESS, ProductionStatus.COMPLETED),
        (ProductionStatus.IN_PROGRESS, ProductionStatus.CANCELLED),
        (ProductionStatus.ON_HOLD, ProductionStatus.IN_PROGRESS),
        (ProductionStatus.ON_HOLD, ProductionStatus.CANCELLED),
    ],
)
def test_validate_production_status_transition_allowed(
    current: ProductionStatus,
    new: ProductionStatus,
) -> None:
    """All permitted production status transitions succeed."""
    validate_production_status_transition(current, new)


@pytest.mark.parametrize("status", list(ProductionStatus))
def test_validate_production_status_same_state_rejected(
    status: ProductionStatus,
) -> None:
    """Transitioning to the same status raises ValueError."""
    with pytest.raises(ValueError, match="same state"):
        validate_production_status_transition(status, status)


@pytest.mark.parametrize("target", list(ProductionStatus))
def test_completed_and_cancelled_are_terminal(
    target: ProductionStatus,
) -> None:
    """COMPLETED and CANCELLED cannot transition to any status."""
    with pytest.raises(ValueError):
        validate_production_status_transition(
            ProductionStatus.COMPLETED, target
        )
    with pytest.raises(ValueError):
        validate_production_status_transition(
            ProductionStatus.CANCELLED, target
        )


@pytest.mark.parametrize(
    ("current", "new"),
    [
        ("planned", ProductionStatus.IN_PROGRESS),
        (ProductionStatus.PLANNED, "in_progress"),
        (1, ProductionStatus.IN_PROGRESS),
        (ProductionStatus.PLANNED, None),
    ],
)
def test_validate_production_status_invalid_types(
    current: object,
    new: object,
) -> None:
    """Non-ProductionStatus arguments raise ValueError."""
    with pytest.raises(ValueError, match="ProductionStatus instance"):
        validate_production_status_transition(current, new)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# 6. ProductionJobCreate schema tests
# ---------------------------------------------------------------------------


def test_production_job_create_valid_preserves_notes(
    utc_now: datetime,
) -> None:
    """Valid ProductionJobCreate preserves raw notes string."""
    order_id = uuid4()
    job = ProductionJobCreate(
        order_id=order_id,
        planned_start_at=utc_now,
        planned_completion_at=utc_now + timedelta(days=1),
        notes="  Keep original spacing  ",
    )
    assert job.order_id == order_id
    assert job.notes == "  Keep original spacing  "


def test_production_job_create_requires_valid_order_id(
    utc_now: datetime,
) -> None:
    """Missing or invalid order_id raises ValidationError."""
    with pytest.raises(ValidationError):
        ProductionJobCreate(  # type: ignore[call-arg]
            planned_start_at=utc_now,
            planned_completion_at=utc_now + timedelta(hours=2),
        )

    with pytest.raises(ValidationError):
        ProductionJobCreate(
            order_id="not-a-uuid",  # type: ignore[arg-type]
            planned_start_at=utc_now,
            planned_completion_at=utc_now + timedelta(hours=2),
        )


def test_production_job_create_rejects_invalid_dates_and_blank_notes(
    utc_now: datetime,
) -> None:
    """Naive dates, reversed dates, and blank notes raise ValidationError."""
    with pytest.raises(ValidationError):
        ProductionJobCreate(
            order_id=uuid4(),
            planned_start_at=datetime(2026, 12, 17, 10, 0, 0),
            planned_completion_at=utc_now + timedelta(hours=2),
        )

    with pytest.raises(ValidationError):
        ProductionJobCreate(
            order_id=uuid4(),
            planned_start_at=utc_now + timedelta(hours=2),
            planned_completion_at=utc_now,
        )

    with pytest.raises(ValidationError):
        ProductionJobCreate(
            order_id=uuid4(),
            planned_start_at=utc_now,
            planned_completion_at=utc_now + timedelta(hours=2),
            notes="   ",
        )


def test_production_job_create_omits_and_ignores_server_fields(
    utc_now: datetime,
) -> None:
    """Server-managed fields are not declared and cannot override schema."""
    for field_name in ("business_id", "status", "id", "created_at"):
        assert field_name not in ProductionJobCreate.model_fields

    job = ProductionJobCreate(
        order_id=uuid4(),
        planned_start_at=utc_now,
        planned_completion_at=utc_now + timedelta(hours=2),
        business_id=uuid4(),  # type: ignore[call-arg]
        status=ProductionStatus.COMPLETED,  # type: ignore[call-arg]
    )
    assert not hasattr(job, "business_id")
    assert not hasattr(job, "status")


# ---------------------------------------------------------------------------
# 7. ProductionJobResponse schema tests
# ---------------------------------------------------------------------------


def test_production_job_response_from_dataclass(utc_now: datetime) -> None:
    """ProductionJobResponse serializes all fields from ProductionJob."""
    business_id = uuid4()
    order_id = uuid4()
    job = ProductionJob(
        business_id=business_id,
        order_id=order_id,
        planned_start_at=utc_now,
        planned_completion_at=utc_now + timedelta(days=3),
        status=ProductionStatus.IN_PROGRESS,
        actual_started_at=utc_now + timedelta(minutes=15),
        notes="Printing in batch #4",
    )

    response = ProductionJobResponse.model_validate(job)

    assert response.id == job.id
    assert response.business_id == business_id
    assert response.order_id == order_id
    assert response.planned_start_at == job.planned_start_at
    assert response.planned_completion_at == job.planned_completion_at
    assert response.status == ProductionStatus.IN_PROGRESS
    assert response.actual_started_at == job.actual_started_at
    assert response.actual_completed_at is None
    assert response.notes == "Printing in batch #4"
    assert response.created_at == job.created_at


def test_production_job_response_rejects_invalid_data() -> None:
    """ProductionJobResponse rejects invalid status or UUID values."""
    with pytest.raises(ValidationError):
        ProductionJobResponse.model_validate(
            {
                "id": "bad-uuid",
                "business_id": uuid4(),
                "order_id": uuid4(),
                "planned_start_at": datetime.now(timezone.utc),
                "planned_completion_at": datetime.now(timezone.utc),
                "status": "unknown_status",
                "created_at": datetime.now(timezone.utc),
            }
        )
