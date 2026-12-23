"""Inventory Agent for evaluating material availability and shortages."""

from decimal import Decimal

from app.agents.base.agent_state import AgentState
from app.agents.base.base_agent import BaseAgent


class InventoryAgent(BaseAgent):
    """Evaluates material requirements and flags stock shortages."""

    name = "inventory"

    def run(self, state: AgentState) -> AgentState:
        """Check requested item quantities against available stock."""
        items = state.payload.get("items", [])
        stock = state.payload.get("available_stock", {})
        shortages: list[dict[str, str]] = []

        for item in items:
            product = item["product_name"]
            needed = Decimal(str(item["quantity"]))
            on_hand = Decimal(str(stock.get(product, "0")))
            if needed > on_hand:
                shortages.append(
                    {
                        "product_name": product,
                        "shortage": str(needed - on_hand),
                    }
                )

        state.payload["inventory_impact"] = {
            "has_shortage": len(shortages) > 0,
            "shortages": shortages,
        }
        return state
