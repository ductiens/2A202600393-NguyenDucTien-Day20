"""Writer agent skeleton."""

import logging

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient


class WriterAgent(BaseAgent):
    """Produces final answer from research and analysis notes."""

    name = "writer"

    def __init__(self):
        super().__init__()
        self.llm_client = LLMClient()
        self.logger = logging.getLogger(__name__)

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.final_answer`.

        TODO(student): Synthesize a clear response with citations or source references.
        """
        
        try:
            # Step 1: Generate final answer
            self.logger.info("Writer generating final answer")
            final_answer = self._write_final_answer(state.request.query, state.research_notes, state.analysis_notes, state.sources)
            state.final_answer = final_answer
            
            # Step 2: Record agent result
            state.add_trace_event("writer", {
                "action": "writing_completed",
                "answer_length": len(final_answer) if final_answer else 0,
                "sources_used": len(state.sources)
            })
            
            self.logger.info("Writer completed final answer")
            return state
            
        except Exception as e:
            error_msg = f"Writer failed: {str(e)}"
            self.logger.error(error_msg)
            state.errors.append(error_msg)
            state.add_trace_event("writer", {"action": "error", "error": error_msg})
            raise StudentTodoError(error_msg)

    def _write_final_answer(self, query: str, research_notes: str, analysis_notes: str, sources) -> str:
        """Write a comprehensive final answer with citations."""
        
        # Create source citations for reference
        source_citations = "\n".join([
            f"[{i+1}] {source.title} - {source.url}"
            for i, source in enumerate(sources)
        ])
        
        system_prompt = """You are a research writer. Your task is to:
1. Synthesize research notes and analysis into a coherent final answer
2. Write in a clear, structured, and engaging manner
3. Include proper citations using [Source X] format
4. Address the original query comprehensively
5. Organize content with logical flow and clear headings
6. Maintain academic/professional tone

Structure your response with:
- Introduction: Brief overview and context
- Main Content: Key findings and insights organized by topic
- Analysis: Interpretation and implications
- Conclusion: Summary and final thoughts
- References: List of sources used

Be comprehensive but concise. Ensure all claims are supported by the research."""
        
        user_prompt = f"""Query: {query}

Research Notes:
{research_notes}

Analysis Notes:
{analysis_notes}

Source Citations:
{source_citations}

Please write a comprehensive final answer that addresses the query using the research and analysis provided."""
        
        response = self.llm_client.complete(system_prompt, user_prompt)
        return response.content
