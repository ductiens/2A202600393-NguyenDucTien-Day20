"""Tracing hooks.

This file intentionally avoids binding to one provider. Students can plug in LangSmith,
Langfuse, OpenTelemetry, or simple JSON traces.
"""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from time import perf_counter
from typing import Any

# Optional LangSmith integration
try:
    from langsmith import Client as LangSmithClient
    from langsmith import traceable
    LANGSMITH_AVAILABLE = True
except ImportError:
    LANGSMITH_AVAILABLE = False
    traceable = lambda func: func  # Fallback decorator

# Initialize LangSmith client if available
langsmith_client = None
if LANGSMITH_AVAILABLE and os.getenv("LANGSMITH_API_KEY"):
    langsmith_client = LangSmithClient()


@contextmanager
def trace_span(name: str, attributes: dict[str, Any] | None = None) -> Iterator[dict[str, Any]]:
    """Enhanced span context with LangSmith integration."""
    
    started = perf_counter()
    span: dict[str, Any] = {"name": name, "attributes": attributes or {}, "duration_seconds": None}
    
    # If LangSmith is available, create a trace
    if langsmith_client:
        try:
            # Create a simple trace in LangSmith
            trace_data = {
                "name": name,
                "start_time": started,
                "inputs": attributes or {},
            }
            
            # You can extend this with proper LangSmith tracing
            # For now, we'll just log locally and optionally to LangSmith
            
        except Exception as e:
            # Fail gracefully if LangSmith tracing fails
            print(f"LangSmith tracing failed: {e}")
    
    try:
        yield span
    finally:
        span["duration_seconds"] = perf_counter() - started
        
        # Log trace completion
        if langsmith_client:
            try:
                # Log completion to LangSmith
                pass  # Implement proper LangSmith completion logging
            except Exception:
                pass  # Fail silently
