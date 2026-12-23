"""FastAPI routes for the Order, Quotation, and Approval vertical slice."""

from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.repositories.vertical_slice_repo import VerticalSliceRepository
from app.db.session import get_db
from app.domain.orders.schemas import OrderCreate
from app.workflows.order_quotation import (
    approve_and_send_quotation,
    create_order_and_draft_quotation,
)

router = APIRouter(prefix="/orders", tags=["orders"])


class ApprovalDecisionIn(BaseModel):
    """Input payload for approving a pending quotation."""

    reviewed_by: str


@router.post("", status_code=201)
def create_order_with_quotation(
    payload: OrderCreate,
    x_business_id: UUID = Header(..., alias="X-Business-ID"),
    db: Session = Depends(get_db),
) -> dict:
    """Create an order, draft a deterministic quotation, and queue approval."""
    repo = VerticalSliceRepository(db)
    try:
        order, quotation, approval_id = create_order_and_draft_quotation(
            repo=repo,
            business_id=x_business_id,
            order_in=payload,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        "order_id": str(order.id),
        "quotation_id": str(quotation.id),
        "approval_id": str(approval_id),
        "quotation_status": quotation.status.value,
        "total_amount": str(quotation.total_amount),
    }


@router.post("/approvals/{approval_id}/approve")
def approve_quotation(
    approval_id: UUID,
    decision: ApprovalDecisionIn,
    x_business_id: UUID = Header(..., alias="X-Business-ID"),
    db: Session = Depends(get_db),
) -> dict:
    """Approve a pending quotation request and mark quotation as SENT."""
    repo = VerticalSliceRepository(db)
    try:
        new_status = approve_and_send_quotation(
            repo=repo,
            business_id=x_business_id,
            approval_id=approval_id,
            reviewed_by=decision.reviewed_by,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return {"approval_id": str(approval_id), "quotation_status": new_status}
