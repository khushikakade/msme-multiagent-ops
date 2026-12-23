"""Pydantic v2 schemas for production job input and output validation."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from app.domain.production.enums import ProductionStatus
from app.domain.production.rules import (
    validate_planned_dates,
    validate_production_notes,
)
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class ProductionJobCreate(BaseModel):
    """Input schema for creating a new production job."""

    order_id: UUID = Field(
        ...,
        description="Unique identifier of the order being produced.",
    )
    planned_start_at: datetime = Field(
        ...,
        description="Timezone-aware planned production start timestamp.",
    )
    planned_completion_at: datetime = Field(
        ...,
        description="Timezone-aware planned production completion timestamp.",
    )
    notes: Optional[str] = Field(
        default=None,
        description="Optional production instructions or notes.",
    )

    @field_validator("notes")
    @classmethod
    def validate_notes(cls, value: Optional[str]) -> Optional[str]:
        """Validate optional notes without modifying the original string."""
        validate_production_notes(value)
        return value

    @model_validator(mode="after")
    def validate_schedule(self) -> "ProductionJobCreate":
        """Validate planned start and completion timestamps."""
        validate_planned_dates(
            self.planned_start_at,
            self.planned_completion_at,
        )
        return self


class ProductionJobResponse(BaseModel):
    """Response schema representing a production job."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(..., description="Unique identifier of the production job.")
    business_id: UUID = Field(
        ...,
        description="Identifier of the business tenant owning this job.",
    )
    order_id: UUID = Field(
        ...,
        description="Unique identifier of the associated order.",
    )
    planned_start_at: datetime = Field(
        ...,
        description="Planned production start timestamp.",
    )
    planned_completion_at: datetime = Field(
        ...,
        description="Planned production completion timestamp.",
    )
    status: ProductionStatus = Field(
        ...,
        description="Current lifecycle status of the production job.",
    )
    actual_started_at: Optional[datetime] = Field(
        default=None,
        description="Actual timestamp when production started.",
    )
    actual_completed_at: Optional[datetime] = Field(
        default=None,
        description="Actual timestamp when production completed.",
    )
    notes: Optional[str] = Field(
        default=None,
        description="Optional production instructions or notes.",
    )
    created_at: datetime = Field(
        ...,
        description="UTC timestamp when the production job was created.",
    )
