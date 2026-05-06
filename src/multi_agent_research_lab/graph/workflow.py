"""LangGraph workflow skeleton."""

import logging
from typing import Dict, Any, Callable

from langgraph.graph import StateGraph, END

from multi_agent_research_lab.agents.supervisor import SupervisorAgent
from multi_agent_research_lab.agents.researcher import ResearcherAgent
from multi_agent_research_lab.agents.analyst import AnalystAgent
from multi_agent_research_lab.agents.writer import WriterAgent
from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.state import ResearchState


class MultiAgentWorkflow:
    """Builds and runs the multi-agent graph.

    Keep orchestration here; keep agent internals in `agents/`.
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize agents
        self.supervisor = SupervisorAgent()
        self.researcher = ResearcherAgent()
        self.analyst = AnalystAgent()
        self.writer = WriterAgent()
        
        # Build the workflow graph
        self.graph = self.build()

    def build(self) -> Any:
        """Create a LangGraph graph.

        TODO(student): Implement nodes, edges, conditional routing, and stop condition.
        Suggested nodes: supervisor, researcher, analyst, writer, optional critic.
        """
        
        # Create the graph
        workflow = StateGraph(ResearchState)
        
        # Add nodes (agents)
        workflow.add_node("supervisor", self._supervisor_node)
        workflow.add_node("researcher", self._researcher_node)
        workflow.add_node("analyst", self._analyst_node)
        workflow.add_node("writer", self._writer_node)
        
        # Add edges
        workflow.set_entry_point("supervisor")
        
        # Add conditional edges from supervisor
        workflow.add_conditional_edges(
            "supervisor",
            self._route_from_supervisor,
            {
                "researcher": "researcher",
                "analyst": "analyst", 
                "writer": "writer",
                "done": END
            }
        )
        
        # All worker agents return to supervisor
        workflow.add_edge("researcher", "supervisor")
        workflow.add_edge("analyst", "supervisor")
        workflow.add_edge("writer", "supervisor")
        
        # Compile the graph
        return workflow.compile()

    def run(self, state: ResearchState) -> ResearchState:
        """Execute the graph and return final state.

        TODO(student): Compile graph, invoke it, and convert result back to ResearchState.
        """
        
        try:
            self.logger.info(f"Starting multi-agent workflow for query: {state.request.query}")
            
            # Invoke the graph
            result = self.graph.invoke(state)
            
            # LangGraph returns dict, convert back to ResearchState
            if isinstance(result, dict):
                final_state = ResearchState(**result)
            else:
                final_state = result
            
            # Log completion
            self.logger.info(f"Workflow completed. Final answer length: {len(final_state.final_answer) if final_state.final_answer else 0}")
            self.logger.info(f"Route history: {final_state.route_history}")
            
            return final_state
            
        except Exception as e:
            error_msg = f"Workflow execution failed: {str(e)}"
            self.logger.error(error_msg)
            state.errors.append(error_msg)
            raise StudentTodoError(error_msg)

    def _supervisor_node(self, state: ResearchState) -> ResearchState:
        """Node function for supervisor agent."""
        return self.supervisor.run(state)

    def _researcher_node(self, state: ResearchState) -> ResearchState:
        """Node function for researcher agent."""
        return self.researcher.run(state)

    def _analyst_node(self, state: ResearchState) -> ResearchState:
        """Node function for analyst agent."""
        return self.analyst.run(state)

    def _writer_node(self, state: ResearchState) -> ResearchState:
        """Node function for writer agent."""
        return self.writer.run(state)

    def _route_from_supervisor(self, state: ResearchState) -> str:
        """Extract routing decision from supervisor's latest action."""
        
        # Get the last route from history
        if state.route_history:
            last_route = state.route_history[-1]
            return last_route
        
        # Fallback to researcher if no route history
        return "researcher"
