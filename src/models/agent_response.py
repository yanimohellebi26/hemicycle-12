"""Agent response contract — the strict JSON every agent must return (spec §7.2).

This is the single most important schema in the system: the orchestrator validates
every LLM reply against it, rejects malformed output (max 2 retries), and logs
parse failures per model for later analysis.

All models are frozen (immutable) per project coding style: validated data is never
mutated in place; transformations return new instances.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

NUM_AGENTS = 12  # Size of the bundled example, not a population limit.
MIN_CONVICTION = 1
MAX_CONVICTION = 10


class Vote(StrEnum):
    """Formal legislative vote cast by an agent each voting round."""

    POUR = "pour"
    CONTRE = "contre"
    ABSTENTION = "abstention"


class RagCitation(BaseModel):
    """A single grounding citation injected from the RAG pipeline."""

    model_config = ConfigDict(frozen=True)

    source: str = Field(..., min_length=1, description="Media/institution name, e.g. 'Cour des Comptes'.")
    excerpt: str = Field(..., min_length=1, description="Quoted snippet the agent relied on.")
    # Filled in by the pipeline (src/rag/grounding.py), never taken from the model.
    url: str | None = Field(default=None, description="Public document, opened at the cited page.")
    verbatim: bool | None = Field(
        default=None, description="Excerpt found word for word in a supplied passage; None = unchecked."
    )


class ServedCall(BaseModel):
    """Which model really produced an answer, written by the orchestrator."""

    model_config = ConfigDict(frozen=True)

    model: str
    host: str | None = Field(default=None, description="Upstream host, when the gateway reports it.")
    used_fallback: bool = False
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0


class AgentResponse(BaseModel):
    """Strict per-round agent output. Matches the JSON schema in spec §7.2.

    Example::

        {
          "agent_id": 1, "round": 3, "position": "...",
          "conviction_score": 7, "target_agents": [2, 9],
          "arguments": ["..."], "rag_citations": [{"source": "Cour des Comptes", "excerpt": "..."}],
          "vote": "pour", "position_changed": true, "change_reason": "..."
        }
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    agent_id: int = Field(..., ge=1)
    round: int = Field(..., ge=0)
    position: str = Field(..., min_length=1)
    conviction_score: int = Field(..., ge=MIN_CONVICTION, le=MAX_CONVICTION)
    target_agents: list[int] = Field(default_factory=list)
    arguments: list[str] = Field(default_factory=list)
    rag_citations: list[RagCitation] = Field(default_factory=list)
    vote: Vote
    position_changed: bool = False
    change_reason: str | None = None
    # Not part of the model's contract: a value sent by a model is dropped at parsing.
    # None in debates stored before December 2026.
    served: ServedCall | None = None

    @field_validator("target_agents")
    @classmethod
    def _validate_targets(cls, agents: list[int]) -> list[int]:
        """Population membership is checked by the orchestrator."""
        for target in agents:
            if target < 1:
                raise ValueError(f"target_agent {target} must be positive")
        return agents

    @model_validator(mode="after")
    def _reason_required_when_changed(self) -> Self:
        # Runs unconditionally (unlike a field validator on a defaulted field).
        if self.position_changed and not self.change_reason:
            raise ValueError("change_reason is required when position_changed is true")
        return self
