"""Command-line entrypoint for the lab starter."""

from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel

from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.schemas import ResearchQuery
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.graph.workflow import MultiAgentWorkflow
from multi_agent_research_lab.observability.logging import configure_logging

app = typer.Typer(help="Multi-Agent Research Lab starter CLI")
console = Console()


def _init() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)


@app.command()
def baseline(
    query: Annotated[str, typer.Option("--query", "-q", help="Research query")],
) -> None:
    """Run a single-agent baseline with LLM integration."""

    _init()
    from time import perf_counter
    from multi_agent_research_lab.services.llm_client import LLMClient
    from multi_agent_research_lab.services.search_client import SearchClient
    from multi_agent_research_lab.observability.tracing import trace_span
    
    # Start timing
    start_time = perf_counter()
    
    # Initialize services
    llm_client = LLMClient()
    search_client = SearchClient()
    
    request = ResearchQuery(query=query)
    state = ResearchState(request=request)
    
    try:
        with trace_span("single_agent_baseline", {"query": query}):
            # Step 1: Search for sources
            with trace_span("search"):
                state.sources = search_client.search(query, max_results=5)
            
            # Step 2: Generate comprehensive response in one shot
            with trace_span("llm_completion"):
                system_prompt = f"""You are a research assistant. Answer the user's query comprehensively.
                
Requirements:
- Use the provided sources to inform your answer
- Include citations where appropriate
- Write in a clear, structured manner
- Target audience: {request.audience}
- Aim for comprehensive coverage of the topic

Available sources:
{chr(10).join([f"- {src.title}: {src.snippet[:200]}..." for src in state.sources])}"""
                
                user_prompt = f"Query: {query}"
                response = llm_client.complete(system_prompt, user_prompt)
                state.final_answer = response.content
    
    except Exception as e:
        state.final_answer = f"Error in single-agent baseline: {str(e)}"
    
    # Calculate metrics
    latency = perf_counter() - start_time
    
    console.print(Panel.fit(
        f"Single-Agent Response (Latency: {latency:.2f}s)\n\n{state.final_answer}", 
        title="Single-Agent Baseline"
    ))


@app.command("multi-agent")
def multi_agent(
    query: Annotated[str, typer.Option("--query", "-q", help="Research query")],
) -> None:
    """Run the multi-agent workflow skeleton."""

    _init()
    state = ResearchState(request=ResearchQuery(query=query))
    workflow = MultiAgentWorkflow()
    try:
        result = workflow.run(state)
    except StudentTodoError as exc:
        console.print(Panel.fit(str(exc), title="Expected TODO", style="yellow"))
        raise typer.Exit(code=2) from exc
    console.print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    app()
