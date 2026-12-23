"""Typed shared state schema for multi-agent workflow orchestration."""

from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class AgentState(BaseModel):
    """Shared structured state passed between specialised agents."""

    business_id: UUID
    order_id: UUID | None = None
    workflow_name: str
    current_step: str = "init"
    requires_human_approval: bool = False
    approval_granted: bool = False
    payload: dict[str, Any] = Field(default_factory=dict)
    errors: list[str] = Field(default_factory=list)
