"""LangGraph multi-agent workflow for order modification impact analysis."""

from typing import Any, TypedDict
from uuid import UUID

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from app.agents.base.agent_state import AgentState
from app.agents.inventory.inventory_agent import InventoryAgent
from app.agents.order_intelligence.order_agent import OrderIntelligenceAgent
from app.agents.pricing.pricing_agent import PricingAgent
from app.agents.production.production_agent import ProductionAgent


class OrderModificationState(TypedDict, total=False):
    """Typed shared state for the LangGraph order-modification workflow."""

    business_id: str
    order_id: str
    items: list[dict[str, Any]]
    available_stock: dict[str, str]
    daily_capacity: int
    pricing_impact: dict[str, Any]
    inventory_impact: dict[str, Any]
    production_impact: dict[str, Any]
    approval_decision: dict[str, Any] | None
    quotation_sent: bool
    errors: list[str]


def _to_agent_state(state: OrderModificationState) -> AgentState:
    return AgentState(
        business_id=UUID(state["business_id"]),
        order_id=UUID(state["order_id"]) if state.get("order_id") else None,
        workflow_name="order_modification",
        payload={
            "items": state.get("items", []),
            "available_stock": state.get("available_stock", {}),
            "daily_capacity": state.get("daily_capacity", 50),
        },
    )


def validate_order_node(state: OrderModificationState) -> dict[str, Any]:
    """Validate order items before fanning out to impact agents."""
    agent_state = OrderIntelligenceAgent().run(_to_agent_state(state))
    return {"errors": agent_state.errors}


def route_after_validation(state: OrderModificationState) -> list[str] | str:
    """Route to END on validation errors, else fan out in parallel."""
    if state.get("errors"):
        return END
    return ["pricing_analysis", "inventory_analysis", "production_analysis"]


def pricing_node(state: OrderModificationState) -> dict[str, Any]:
    """Run deterministic PricingAgent."""
    agent_state = PricingAgent().run(_to_agent_state(state))
    return {"pricing_impact": agent_state.payload["pricing"]}


def inventory_node(state: OrderModificationState) -> dict[str, Any]:
    """Run InventoryAgent."""
    agent_state = InventoryAgent().run(_to_agent_state(state))
    return {"inventory_impact": agent_state.payload["inventory_impact"]}


def production_node(state: OrderModificationState) -> dict[str, Any]:
    """Run ProductionAgent."""
    agent_state = ProductionAgent().run(_to_agent_state(state))
    return {"production_impact": agent_state.payload["production_impact"]}


def human_approval_node(state: OrderModificationState) -> dict[str, Any]:
    """Pause execution for human-in-the-loop approval before sending quote."""
    decision = interrupt(
        {
            "action": "send_updated_quotation",
            "order_id": state.get("order_id"),
            "pricing_impact": state.get("pricing_impact"),
            "inventory_impact": state.get("inventory_impact"),
            "production_impact": state.get("production_impact"),
        }
    )
    return {"approval_decision": decision}


def route_after_approval(state: OrderModificationState) -> str:
    """Send updated quotation only if human approved."""
    decision = state.get("approval_decision") or {}
    if decision.get("approved") is True:
        return "send_updated_quotation"
    return END


def send_updated_quotation_node(
    state: OrderModificationState,
) -> dict[str, Any]:
    """Mark updated quotation as sent after human approval."""
    return {"quotation_sent": True}


def build_order_modification_graph(checkpointer: MemorySaver | None = None):
    """Compile the LangGraph order-modification StateGraph."""
    builder = StateGraph(OrderModificationState)
    builder.add_node("validate_order", validate_order_node)
    builder.add_node("pricing_analysis", pricing_node)
    builder.add_node("inventory_analysis", inventory_node)
    builder.add_node("production_analysis", production_node)
    builder.add_node("human_approval", human_approval_node)
    builder.add_node("send_updated_quotation", send_updated_quotation_node)

    builder.add_edge(START, "validate_order")
    builder.add_conditional_edges(
        "validate_order",
        route_after_validation,
        ["pricing_analysis", "inventory_analysis", "production_analysis", END],
    )
    builder.add_edge("pricing_analysis", "human_approval")
    builder.add_edge("inventory_analysis", "human_approval")
    builder.add_edge("production_analysis", "human_approval")
    builder.add_conditional_edges(
        "human_approval",
        route_after_approval,
        ["send_updated_quotation", END],
    )
    builder.add_edge("send_updated_quotation", END)

    return builder.compile(checkpointer=checkpointer or MemorySaver())
