"""Multi-LLM router — provider abstraction (spec §4, §2.5).

``LiteLLMRouter`` is imported on first use: the live session (``src/live``) runs in a
small serverless function that has its own Gemini client and does not install LiteLLM.
"""

from typing import TYPE_CHECKING

from src.router.base import CompletionResult, LLMRouter, RouterError

if TYPE_CHECKING:
    from src.router.litellm_router import LiteLLMRouter

__all__ = ["CompletionResult", "LLMRouter", "LiteLLMRouter", "RouterError"]


def __getattr__(name: str):
    if name == "LiteLLMRouter":
        from src.router.litellm_router import LiteLLMRouter

        return LiteLLMRouter
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
