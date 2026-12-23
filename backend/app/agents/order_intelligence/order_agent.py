"""Order Intelligence Agent for validating and structuring order intake."""

from app.agents.base.agent_state import AgentState
from app.agents.base.base_agent import BaseAgent


class OrderIntelligenceAgent(BaseAgent):
    """Extracts and validates structured order details from state payload."""

    name = "order_intelligence"

    def run(self, state: AgentState) -> AgentState:
        """Validate required order fields in state.payload."""
        items = state.payload.get("items", [])
        if not items:
            state.errors.append("OrderIntelligenceAgent: missing order items.")
            return state
        state.current_step = "order_validated"
        return state
