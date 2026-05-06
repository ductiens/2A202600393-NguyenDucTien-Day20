"""LLM client abstraction.

Production note: agents should depend on this interface instead of importing an SDK directly.
"""

from dataclasses import dataclass
import logging
from typing import Optional

import openai
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.errors import StudentTodoError


@dataclass(frozen=True)
class LLMResponse:
    content: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None


class LLMClient:
    """Provider-agnostic LLM client skeleton."""

    def __init__(self):
        self.settings = get_settings()
        self.logger = logging.getLogger(__name__)
        
        # Initialize OpenAI client
        if self.settings.openai_api_key:
            self.client = openai.OpenAI(api_key=self.settings.openai_api_key)
        else:
            self.client = None
            self.logger.warning("OpenAI API key not configured")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type((openai.RateLimitError, openai.APITimeoutError))
    )
    def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        """Return a model completion.

        TODO(student): Connect OpenAI, Azure OpenAI, or another provider.
        Keep retry, timeout, and token logging here rather than inside agents.
        """
        
        if not self.client:
            raise StudentTodoError("OpenAI client not initialized. Please set OPENAI_API_KEY.")

        try:
            response = self.client.chat.completions.create(
                model=self.settings.openai_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=2000,
                timeout=self.settings.timeout_seconds
            )

            content = response.choices[0].message.content
            usage = response.usage
            
            # Calculate approximate cost (GPT-4o-mini pricing)
            cost_per_1k_input = 0.00015  # $0.15 per 1M input tokens
            cost_per_1k_output = 0.0006   # $0.60 per 1M output tokens
            
            input_cost = (usage.prompt_tokens / 1000) * cost_per_1k_input if usage.prompt_tokens else 0
            output_cost = (usage.completion_tokens / 1000) * cost_per_1k_output if usage.completion_tokens else 0
            total_cost = input_cost + output_cost

            return LLMResponse(
                content=content,
                input_tokens=usage.prompt_tokens,
                output_tokens=usage.completion_tokens,
                cost_usd=total_cost
            )

        except openai.APIError as e:
            self.logger.error(f"OpenAI API error: {e}")
            raise StudentTodoError(f"LLM API error: {e}")
        except Exception as e:
            self.logger.error(f"Unexpected error in LLM client: {e}")
            raise StudentTodoError(f"Unexpected error: {e}")
