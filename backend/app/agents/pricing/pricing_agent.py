"""Pricing Agent for deterministic Decimal quotation calculations."""

from decimal import Decimal

from app.agents.base.agent_state import AgentState
from app.agents.base.base_agent import BaseAgent
from app.core.constants import DEFAULT_GST_RATE


class PricingAgent(BaseAgent):
    """Computes deterministic subtotal, GST, and total using Decimal."""

    name = "pricing"

    def run(self, state: AgentState) -> AgentState:
        """Calculate pricing from state.payload['items'] without floats."""
        items = state.payload.get("items", [])
        subtotal = sum(
            (
                Decimal(str(i["unit_price"])) * int(i["quantity"])
                for i in items
            ),
            Decimal("0.00"),
        )
        tax = subtotal * DEFAULT_GST_RATE
        total = subtotal + tax
        state.payload["pricing"] = {
            "subtotal": str(subtotal),
            "tax": str(tax),
            "total": str(total),
        }
        state.requires_human_approval = True
        state.current_step = "pricing_calculated"
        return state
