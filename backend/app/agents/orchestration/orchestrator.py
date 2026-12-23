"""Orchestrator coordinating specialised agents over shared AgentState."""

from app.agents.base.agent_state import AgentState
from app.agents.base.base_agent import BaseAgent


class WorkflowOrchestrator:
    """Executes an ordered pipeline of specialised agents."""

    def __init__(self, agents: list[BaseAgent]) -> None:
        self.agents = agents

    def run(self, state: AgentState) -> AgentState:
        """Run each agent sequentially, stopping if errors occur."""
        for agent in self.agents:
            state = agent.run(state)
            if state.errors:
                break
        return state
