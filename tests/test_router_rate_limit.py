"""Un fournisseur à débit limité est réessayé au rythme qu'il demande, avant tout repli."""

import litellm
import pytest
from src.router import LiteLLMRouter
from src.router.litellm_router import RATE_LIMIT_ATTEMPTS

from tests.test_router import _agent, _dummy_settings, _fake_response


async def test_rate_limited_model_waits_as_asked_before_any_fallback(monkeypatch):
    waits, calls = [], []

    async def fake_sleep(seconds):
        waits.append(seconds)

    async def fake_acompletion(**kwargs):
        calls.append(kwargs["model"])
        if len(calls) < RATE_LIMIT_ATTEMPTS:
            raise litellm.RateLimitError(
                "Limit 8000, Used 2806. Please try again in 8.865s.", "groq", "primary-model"
            )
        return _fake_response("enfin")

    monkeypatch.setattr("src.router.litellm_router.asyncio.sleep", fake_sleep)
    monkeypatch.setattr(litellm, "completion_cost", lambda completion_response: 0.001)
    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)
    router = LiteLLMRouter(settings=_dummy_settings(), max_retries=3, base_delay=0.0)
    result = await router.complete(_agent(), "q", temperature=0.7, max_tokens=100)

    assert not result.used_fallback
    assert set(calls) == {"groq/primary-model"}
    assert waits == [pytest.approx(9.365)] * (RATE_LIMIT_ATTEMPTS - 1)
