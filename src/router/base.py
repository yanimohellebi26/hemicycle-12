"""Router interface and result type. Concrete LiteLLM implementation lands in Phase 2."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict

from src.models.debate import SystemConfig


class RouterError(RuntimeError):
    """Raised when every model (primary + fallback) fails for an agent."""


class CompletionResult(BaseModel):
    """One LLM call result with cost accounting (spec §2.5 cost tracking)."""

    model_config = ConfigDict(frozen=True)

    agent_id: int
    model: str
    content: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    used_fallback: bool = False
    retries: int = 0
    # Upstream host that actually served the call, when the gateway reports it
    # (OpenRouter: "DeepInfra", "Groq"...). None for direct provider calls.
    served_by: str | None = None


@runtime_checkable
class LLMRouter(Protocol):
    """Abstraction every provider call goes through.

    Implementations must: map agent -> model (config-driven), retry with
    exponential backoff (max 3), fall back to the agent's fallback model,
    rate-limit per provider, track cost, and enforce JSON output.
    """

    async def complete(
        self,
        agent: SystemConfig,
        prompt: str,
        *,
        temperature: float,
        max_tokens: int,
        json_mode: bool = True,
    ) -> CompletionResult: ...
