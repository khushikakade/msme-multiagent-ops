"""Abstract base interface for all specialised business agents."""

from abc import ABC, abstractmethod

from app.agents.base.agent_state import AgentState


class BaseAgent(ABC):
    """Contract that every specialised agent must implement."""

    name: str = "base_agent"

    @abstractmethod
    def run(self, state: AgentState) -> AgentState:
        """Execute the agent's responsibility and return updated shared state."""
