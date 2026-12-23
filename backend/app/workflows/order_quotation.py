"""End-to-end workflow for Order intake, Quotation calculation, and Approval."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import UUID

from app.core.constants import DEFAULT_GST_RATE
from app.db.repositories.vertical_slice_repo import VerticalSliceRepository
from app.domain.orders.models import Order, OrderItem
from app.domain.orders.rules import validate_delivery_date, validate_order_items
from app.domain.orders.schemas import OrderCreate
from app.domain.quotations.enums import QuotationStatus
from app.domain.quotations.models import Quotation, QuotationItem
from app.domain.quotations.rules import validate_quotation_status_transition


def create_order_and_draft_quotation(
    repo: VerticalSliceRepository,
    business_id: UUID,
    order_in: OrderCreate,
    estimated_cost: Decimal | None = None,
) -> tuple[Order, Quotation, UUID]:
    """Create an Order, compute a deterministic Quotation, and request approval."""
    items = [
        OrderItem(
            product_name=i.product_name,
            quantity=i.quantity,
            unit_price=i.unit_price,
            variant=i.variant,
            customization_details=i.customization_details,
        )
        for i in order_in.items
    ]
    validate_order_items(items)
    validate_delivery_date(order_in.requested_delivery_date)

    order = Order(
        business_id=business_id,
        customer_id=order_in.customer_id,
        requested_delivery_date=order_in.requested_delivery_date,
        channel=order_in.channel,
        items=items,
        currency=order_in.currency,
        notes=order_in.notes,
    )
    repo.save_order(order)

    quote_items = [
        QuotationItem(
            description=i.product_name,
            quantity=i.quantity,
            unit_price=i.unit_price,
        )
        for i in order.items
    ]
    quotation = Quotation(
        business_id=business_id,
        customer_id=order.customer_id,
        order_id=order.id,
        items=quote_items,
        valid_until=datetime.now(timezone.utc) + timedelta(days=7),
        gst_rate=DEFAULT_GST_RATE,
        estimated_cost=estimated_cost,
        status=QuotationStatus.DRAFT,
    )
    repo.save_quotation(quotation)

    approval = repo.create_approval_request(
        business_id=business_id,
        entity_type="quotation",
        entity_id=quotation.id,
        action="send_quotation",
    )
    return order, quotation, approval.id


def approve_and_send_quotation(
    repo: VerticalSliceRepository,
    business_id: UUID,
    approval_id: UUID,
    reviewed_by: str,
) -> str:
    """Approve a pending quotation request and transition quotation to SENT."""
    approval = repo.decide_approval(
        business_id=business_id,
        approval_id=approval_id,
        approved=True,
        reviewed_by=reviewed_by,
    )
    if approval is None:
        raise ValueError("Approval request not found.")

    orm_quote = repo.get_quotation(business_id, approval.entity_id)
    if orm_quote is None:
        raise ValueError("Quotation not found.")

    current = QuotationStatus(orm_quote.status)
    validate_quotation_status_transition(current, QuotationStatus.SENT)
    orm_quote.status = QuotationStatus.SENT.value
    repo.db.commit()
    return orm_quote.status
