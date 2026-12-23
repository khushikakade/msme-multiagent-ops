"""Integration test for the Order -> Quotation -> Approval vertical slice."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


def test_order_quotation_approval_vertical_slice() -> None:
    """End-to-end test: create order -> draft quotation -> approve & send."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=engine
    )
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    business_id = str(uuid4())
    customer_id = str(uuid4())
    delivery_date = (
        datetime.now(timezone.utc) + timedelta(days=5)
    ).isoformat()

    create_resp = client.post(
        "/orders",
        headers={"X-Business-ID": business_id},
        json={
            "customer_id": customer_id,
            "requested_delivery_date": delivery_date,
            "channel": "whatsapp",
            "items": [
                {
                    "product_name": "Custom Cotton T-Shirt",
                    "quantity": 10,
                    "unit_price": "100.00",
                }
            ],
        },
    )
    assert create_resp.status_code == 201
    data = create_resp.json()
    assert data["quotation_status"] == "draft"
    assert data["total_amount"] == "1180.0000"

    approve_resp = client.post(
        f"/orders/approvals/{data['approval_id']}/approve",
        headers={"X-Business-ID": business_id},
        json={"reviewed_by": "owner@dwisakhi.in"},
    )
    assert approve_resp.status_code == 200
    assert approve_resp.json()["quotation_status"] == "sent"

    app.dependency_overrides.clear()
