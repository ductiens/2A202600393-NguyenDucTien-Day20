"""Search client abstraction for ResearcherAgent."""

import logging
from typing import List

from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.schemas import SourceDocument


class SearchClient:
    """Provider-agnostic search client skeleton."""

    def __init__(self):
        self.settings = get_settings()
        self.logger = logging.getLogger(__name__)

    def search(self, query: str, max_results: int = 5) -> List[SourceDocument]:
        """Search for documents relevant to a query.

        TODO(student): Implement with Tavily, Bing, SerpAPI, internal docs, or a local mock.
        """
        
        # Mock search implementation for demo purposes
        # In production, replace with actual search API call
        mock_results = self._mock_search(query, max_results)
        
        # If Tavily API key is available, use real search
        if self.settings.tavily_api_key:
            try:
                return self._tavily_search(query, max_results)
            except Exception as e:
                self.logger.warning(f"Tavily search failed, falling back to mock: {e}")
                return mock_results
        
        return mock_results

    def _mock_search(self, query: str, max_results: int) -> List[SourceDocument]:
        """Mock search for testing without API keys."""
        
        mock_docs = [
            SourceDocument(
                title=f"Research Paper on {query} - Example 1",
                url="https://example.com/paper1",
                snippet=f"This is a mock research paper discussing various aspects of {query}. "
                       f"The paper covers recent developments and theoretical frameworks "
                       f"related to {query} with comprehensive analysis.",
                metadata={"source": "mock", "relevance_score": 0.95}
            ),
            SourceDocument(
                title=f"Comprehensive Guide to {query} - Example 2",
                url="https://example.com/guide2",
                snippet=f"A comprehensive guide covering practical applications of {query}. "
                       f"This resource includes implementation details, best practices, "
                       f"and case studies demonstrating effective use of {query}.",
                metadata={"source": "mock", "relevance_score": 0.88}
            ),
            SourceDocument(
                title=f"Latest Trends in {query} - Example 3",
                url="https://example.com/trends3",
                snippet=f"Analysis of latest trends and future directions in {query}. "
                       f"This document examines emerging patterns, technological advances, "
                       f"and potential future developments in the field of {query}.",
                metadata={"source": "mock", "relevance_score": 0.82}
            ),
            SourceDocument(
                title=f"Technical Documentation for {query} - Example 4",
                url="https://example.com/docs4",
                snippet=f"Technical documentation providing detailed specifications and "
                       f"implementation guidelines for {query}. Includes API references, "
                       f"configuration options, and troubleshooting guides.",
                metadata={"source": "mock", "relevance_score": 0.75}
            ),
            SourceDocument(
                title=f"Case Study: {query} in Practice - Example 5",
                url="https://example.com/case5",
                snippet=f"Real-world case study demonstrating practical applications of {query}. "
                       f"Documents challenges faced, solutions implemented, and results achieved "
                       f"in production environments using {query}.",
                metadata={"source": "mock", "relevance_score": 0.70}
            )
        ]
        
        return mock_docs[:max_results]

    def _tavily_search(self, query: str, max_results: int) -> List[SourceDocument]:
        """Real search using Tavily API."""
        try:
            import tavily
        except ImportError:
            raise StudentTodoError("tavily-python package not installed. Install with: pip install tavily-python")
        
        client = tavily.TavilyClient(api_key=self.settings.tavily_api_key)
        
        response = client.search(
            query=query,
            max_results=max_results,
            include_raw_content=True,
            search_depth="advanced"
        )
        
        documents = []
        for result in response.get("results", []):
            doc = SourceDocument(
                title=result.get("title", ""),
                url=result.get("url", ""),
                snippet=result.get("content", ""),
                metadata={
                    "source": "tavily",
                    "score": result.get("score", 0.0),
                    "published_date": result.get("published_date")
                }
            )
            documents.append(doc)
        
        return documents
