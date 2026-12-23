"""Tests for OrderIntelligenceAgent, PricingAgent, and WorkflowOrchestrator."""

from uuid import uuid4

from app.agents.base.agent_state import AgentState
from app.agents.orchestration.orchestrator import WorkflowOrchestrator
from app.agents.order_intelligence.order_agent import OrderIntelligenceAgent
from app.agents.pricing.pricing_agent import PricingAgent


def test_orchestrator_runs_order_and_pricing_agents() -> None:
    """Orchestrator validates order and computes deterministic pricing."""
    orchestrator = WorkflowOrchestrator(
        agents=[OrderIntelligenceAgent(), PricingAgent()]
    )
    state = AgentState(
        business_id=uuid4(),
        workflow_name="order_quotation",
        payload={
            "items": [
                {"product_name": "T-Shirt", "quantity": 10, "unit_price": "100.00"}
            ]
        },
    )

    result = orchestrator.run(state)

    assert not result.errors
    assert result.current_step == "pricing_calculated"
    assert result.requires_human_approval is True
    assert result.payload["pricing"]["subtotal"] == "1000.00"
    assert result.payload["pricing"]["total"] == "1180.0000"
