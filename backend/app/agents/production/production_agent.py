"""Production Planning Agent for evaluating capacity and deadline impact."""

from app.agents.base.agent_state import AgentState
from app.agents.base.base_agent import BaseAgent


class ProductionAgent(BaseAgent):
    """Evaluates whether an order modification fits production capacity."""

    name = "production"

    def run(self, state: AgentState) -> AgentState:
        """Assess capacity impact based on total units and daily capacity."""
        items = state.payload.get("items", [])
        total_units = sum(int(i["quantity"]) for i in items)
        daily_capacity = int(state.payload.get("daily_capacity", 50))
        estimated_days = max(1, (total_units + daily_capacity - 1) // daily_capacity)

        state.payload["production_impact"] = {
            "total_units": total_units,
            "estimated_days": estimated_days,
            "capacity_warning": total_units > daily_capacity * 3,
        }
        return state
