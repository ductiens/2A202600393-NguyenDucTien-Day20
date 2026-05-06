"""Supervisor / router skeleton."""

import logging
from typing import Literal

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.state import ResearchState


class SupervisorAgent(BaseAgent):
    """Decides which worker should run next and when to stop."""

    name = "supervisor"

    def __init__(self):
        super().__init__()
        self.settings = get_settings()
        self.logger = logging.getLogger(__name__)

    def run(self, state: ResearchState) -> ResearchState:
        """Update `state.route_history` with the next route.

        TODO(student): Implement routing policy. Suggested steps:
        - Inspect request, current notes, and missing fields.
        - Choose one of: researcher, analyst, writer, done.
        - Enforce max iterations and failure fallback.
        """
        
        # Check if we've exceeded max iterations
        if state.iteration >= self.settings.max_iterations:
            state.record_route("done")
            state.add_trace_event("supervisor", {
                "action": "max_iterations_reached",
                "iteration": state.iteration,
                "reason": "Maximum iterations exceeded"
            })
            self.logger.warning(f"Max iterations ({self.settings.max_iterations}) reached, stopping")
            return state

        # Determine next step based on current state
        next_route = self._determine_next_route(state)
        
        # Record the routing decision
        state.record_route(next_route)
        state.add_trace_event("supervisor", {
            "action": "route_decision",
            "next_route": next_route,
            "iteration": state.iteration,
            "reasoning": self._get_routing_reasoning(state, next_route)
        })
        
        self.logger.info(f"Supervisor routing to: {next_route} (iteration {state.iteration})")
        return state

    def _determine_next_route(self, state: ResearchState) -> str:
        """Determine the next agent to run based on current state."""
        
        # If we have a final answer, we're done
        if state.final_answer:
            return "done"
        
        # If we don't have research notes yet, start with researcher
        if not state.research_notes:
            return "researcher"
        
        # If we have research notes but no analysis, go to analyst
        if not state.analysis_notes:
            return "analyst"
        
        # If we have both research and analysis notes, go to writer
        if not state.final_answer:
            return "writer"
        
        # Default fallback
        return "done"

    def _get_routing_reasoning(self, state: ResearchState, next_route: str) -> str:
        """Get human-readable reasoning for routing decision."""
        
        reasoning_map = {
            "researcher": "No research notes available, need to gather sources",
            "analyst": "Research notes available, need analysis", 
            "writer": "Analysis complete, need to synthesize final answer",
            "done": "Final answer ready or max iterations reached"
        }
        
        return reasoning_map.get(next_route, "Unknown routing decision")
