"""Repository abstractions for Orders, Quotations, and Approvals."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.vertical_slice import (
    ApprovalRequestORM,
    OrderItemORM,
    OrderORM,
    QuotationORM,
)
from app.domain.orders.models import Order
from app.domain.quotations.models import Quotation


class VerticalSliceRepository:
    """Tenant-scoped persistence operations for the Order-Quotation-Approval slice."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def save_order(self, order: Order) -> OrderORM:
        """Persist an Order domain object and its items."""
        orm_order = OrderORM(
            id=order.id,
            business_id=order.business_id,
            customer_id=order.customer_id,
            requested_delivery_date=order.requested_delivery_date,
            channel=order.channel.value,
            status=order.status.value,
            currency=order.currency,
            notes=order.notes,
            created_at=order.created_at,
            items=[
                OrderItemORM(
                    id=item.id,
                    product_name=item.product_name,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    variant=item.variant,
                    customization_details=item.customization_details,
                )
                for item in order.items
            ],
        )
        self.db.add(orm_order)
        self.db.commit()
        self.db.refresh(orm_order)
        return orm_order

    def get_order(self, business_id: UUID, order_id: UUID) -> OrderORM | None:
        """Fetch an order scoped by business_id."""
        stmt = select(OrderORM).where(
            OrderORM.business_id == business_id,
            OrderORM.id == order_id,
        )
        return self.db.scalar(stmt)

    def save_quotation(self, quotation: Quotation) -> QuotationORM:
        """Persist a Quotation domain object."""
        orm_quote = QuotationORM(
            id=quotation.id,
            business_id=quotation.business_id,
            customer_id=quotation.customer_id,
            order_id=quotation.order_id,
            items_json=[
                {
                    "description": item.description,
                    "quantity": item.quantity,
                    "unit_price": str(item.unit_price),
                }
                for item in quotation.items
            ],
            valid_until=quotation.valid_until,
            discount_amount=quotation.discount_amount,
            gst_rate=quotation.gst_rate,
            estimated_cost=quotation.estimated_cost,
            status=quotation.status.value,
            notes=quotation.notes,
            created_at=quotation.created_at,
        )
        self.db.add(orm_quote)
        self.db.commit()
        self.db.refresh(orm_quote)
        return orm_quote

    def get_quotation(
        self, business_id: UUID, quotation_id: UUID
    ) -> QuotationORM | None:
        """Fetch a quotation scoped by business_id."""
        stmt = select(QuotationORM).where(
            QuotationORM.business_id == business_id,
            QuotationORM.id == quotation_id,
        )
        return self.db.scalar(stmt)

    def create_approval_request(
        self,
        business_id: UUID,
        entity_type: str,
        entity_id: UUID,
        action: str,
    ) -> ApprovalRequestORM:
        """Create a pending human approval request."""
        req = ApprovalRequestORM(
            business_id=business_id,
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            status="pending",
        )
        self.db.add(req)
        self.db.commit()
        self.db.refresh(req)
        return req

    def decide_approval(
        self,
        business_id: UUID,
        approval_id: UUID,
        approved: bool,
        reviewed_by: str,
        notes: str | None = None,
    ) -> ApprovalRequestORM | None:
        """Approve or reject a pending approval request."""
        stmt = select(ApprovalRequestORM).where(
            ApprovalRequestORM.business_id == business_id,
            ApprovalRequestORM.id == approval_id,
        )
        req = self.db.scalar(stmt)
        if req is None:
            return None
        req.status = "approved" if approved else "rejected"
        req.reviewed_by = reviewed_by
        req.notes = notes
        self.db.commit()
        self.db.refresh(req)
        return req
