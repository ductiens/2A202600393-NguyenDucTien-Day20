"""Researcher agent skeleton."""

import logging

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.services.search_client import SearchClient


class ResearcherAgent(BaseAgent):
    """Collects sources and creates concise research notes."""

    name = "researcher"

    def __init__(self):
        super().__init__()
        self.llm_client = LLMClient()
        self.search_client = SearchClient()
        self.logger = logging.getLogger(__name__)

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.sources` and `state.research_notes`.

        TODO(student): Implement search, source filtering, citation capture, and notes.
        """
        
        try:
            # Step 1: Search for relevant sources
            self.logger.info(f"Researcher searching for: {state.request.query}")
            sources = self.search_client.search(state.request.query, max_results=5)
            state.sources = sources
            
            # Step 2: Create research notes using LLM
            research_notes = self._create_research_notes(state.request.query, sources)
            state.research_notes = research_notes
            
            # Step 3: Record agent result
            state.add_trace_event("researcher", {
                "action": "research_completed",
                "sources_found": len(sources),
                "notes_length": len(research_notes) if research_notes else 0
            })
            
            self.logger.info(f"Researcher completed: found {len(sources)} sources, created notes")
            return state
            
        except Exception as e:
            error_msg = f"Researcher failed: {str(e)}"
            self.logger.error(error_msg)
            state.errors.append(error_msg)
            state.add_trace_event("researcher", {"action": "error", "error": error_msg})
            raise StudentTodoError(error_msg)

    def _create_research_notes(self, query: str, sources) -> str:
        """Create concise research notes from sources."""
        
        # Format sources for the prompt
        sources_text = "\n\n".join([
            f"Source {i+1}: {source.title}\nURL: {source.url}\nContent: {source.snippet[:500]}..."
            for i, source in enumerate(sources)
        ])
        
        system_prompt = """You are a research assistant. Your task is to:
1. Analyze the provided sources about the query
2. Extract key information and insights
3. Create concise, well-structured research notes
4. Include important facts, findings, and source references
5. Organize information logically with clear headings

Focus on accuracy and relevance. Cite sources using [Source X] format."""
        
        user_prompt = f"""Query: {query}

Sources:
{sources_text}

Please create comprehensive research notes based on these sources."""
        
        response = self.llm_client.complete(system_prompt, user_prompt)
        return response.content
