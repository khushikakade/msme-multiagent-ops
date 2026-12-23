"""Tests for the LangGraph order-modification workflow with HITL interrupt."""

from uuid import uuid4

from app.workflows.order_modification import build_order_modification_graph
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command


def test_order_modification_parallel_analysis_and_hitl_approval() -> None:
    """Graph fans out in parallel, interrupts for approval, and resumes."""
    graph = build_order_modification_graph(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": str(uuid4())}}

    initial_state = {
        "business_id": str(uuid4()),
        "order_id": str(uuid4()),
        "items": [
            {
                "product_name": "Custom Cotton T-Shirt",
                "quantity": 100,
                "unit_price": "200.00",
            }
        ],
        "available_stock": {"Custom Cotton T-Shirt": "60"},
        "daily_capacity": 40,
        "quotation_sent": False,
    }

    paused = graph.invoke(initial_state, config=config)
    assert "__interrupt__" in paused
    assert paused["pricing_impact"]["total"] == "23600.0000"
    assert paused["inventory_impact"]["has_shortage"] is True
    assert paused["inventory_impact"]["shortages"][0]["shortage"] == "40"
    assert paused["production_impact"]["estimated_days"] == 3

    resumed = graph.invoke(
        Command(resume={"approved": True, "reviewed_by": "owner@business.in"}),
        config=config,
    )
    assert resumed["quotation_sent"] is True
    assert resumed["approval_decision"]["approved"] is True


def test_order_modification_validation_error_short_circuits() -> None:
    """Empty items route directly to END without hitting human approval."""
    graph = build_order_modification_graph(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": str(uuid4())}}

    result = graph.invoke(
        {
            "business_id": str(uuid4()),
            "order_id": str(uuid4()),
            "items": [],
        },
        config=config,
    )
    assert "__interrupt__" not in result
    assert len(result["errors"]) == 1
