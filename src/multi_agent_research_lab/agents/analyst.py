"""Analyst agent skeleton."""

import logging

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient


class AnalystAgent(BaseAgent):
    """Turns research notes into structured insights."""

    name = "analyst"

    def __init__(self):
        super().__init__()
        self.llm_client = LLMClient()
        self.logger = logging.getLogger(__name__)

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.analysis_notes`.

        TODO(student): Extract key claims, compare viewpoints, and flag weak evidence.
        """
        
        try:
            # Step 1: Analyze research notes
            self.logger.info("Analyst analyzing research notes")
            analysis_notes = self._analyze_research_notes(state.request.query, state.research_notes, state.sources)
            state.analysis_notes = analysis_notes
            
            # Step 2: Record agent result
            state.add_trace_event("analyst", {
                "action": "analysis_completed",
                "notes_length": len(analysis_notes) if analysis_notes else 0,
                "sources_analyzed": len(state.sources)
            })
            
            self.logger.info("Analyst completed analysis")
            return state
            
        except Exception as e:
            error_msg = f"Analyst failed: {str(e)}"
            self.logger.error(error_msg)
            state.errors.append(error_msg)
            state.add_trace_event("analyst", {"action": "error", "error": error_msg})
            raise StudentTodoError(error_msg)

    def _analyze_research_notes(self, query: str, research_notes: str, sources) -> str:
        """Analyze research notes and extract structured insights."""
        
        # Create source summary for context
        source_summary = "\n".join([
            f"- {source.title}: {source.snippet[:100]}..."
            for source in sources
        ])
        
        system_prompt = """You are a research analyst. Your task is to:
1. Analyze the provided research notes and sources
2. Extract key claims and findings
3. Identify patterns, trends, and relationships
4. Compare different viewpoints or approaches
5. Flag weak evidence or potential biases
6. Structure the analysis with clear sections

Create a comprehensive analysis that includes:
- Key Findings: Main insights from the research
- Comparative Analysis: Different perspectives or approaches
- Evidence Assessment: Quality and reliability of sources
- Knowledge Gaps: What information is missing
- Implications: What the findings mean for the query

Be critical and analytical in your assessment."""
        
        user_prompt = f"""Query: {query}

Research Notes:
{research_notes}

Sources Overview:
{source_summary}

Please provide a detailed analysis of these research findings."""
        
        response = self.llm_client.complete(system_prompt, user_prompt)
        return response.content
