"""Router logic tests — retry, fallback, cost accounting (mocked, no network)."""

from types import SimpleNamespace

import litellm
import pytest
from src.models.debate import SystemConfig
from src.router import LiteLLMRouter, RouterError


def _agent() -> SystemConfig:
    return SystemConfig(
        agent_id=5,
        archetype="Le Non-Aligne",
        provider="groq",
        model="groq/primary-model",
        is_local=False,
        fallback_model="cerebras/fallback-model",
        system_prompt="Ni Est ni Ouest.",
    )


def _fake_response(content: str = "ok", pt: int = 10, ct: int = 5):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
        usage=SimpleNamespace(prompt_tokens=pt, completion_tokens=ct),
    )


@pytest.fixture(autouse=True)
def _stub_cost(monkeypatch):
    monkeypatch.setattr(litellm, "completion_cost", lambda completion_response: 0.001)


@pytest.fixture
def router() -> LiteLLMRouter:
    # No real settings/keys needed; base_delay tiny so retries don't slow tests.
    return LiteLLMRouter(settings=_dummy_settings(), max_retries=3, base_delay=0.0)


def _dummy_settings():
    # Minimal stand-in: populate_provider_env just reads attrs (all None here).
    from src.settings import Settings

    return Settings(_env_file=None)


async def test_primary_success(monkeypatch, router):
    async def fake_acompletion(**kwargs):
        assert kwargs["model"] == "groq/primary-model"
        return _fake_response("primary answer")

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)

    result = await router.complete(_agent(), "q", temperature=0.7, max_tokens=100)

    assert result.content == "primary answer"
    assert result.used_fallback is False
    assert result.retries == 0
    assert result.input_tokens == 10
    assert result.output_tokens == 5
    assert result.cost_usd == pytest.approx(0.001)


async def test_retries_then_succeeds(monkeypatch, router):
    calls = {"n": 0}

    async def fake_acompletion(**kwargs):
        calls["n"] += 1
        if calls["n"] < 3:  # fail twice, succeed on the 3rd
            raise RuntimeError("transient 503")
        return _fake_response("recovered")

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)

    result = await router.complete(_agent(), "q", temperature=0.7, max_tokens=100)

    assert result.content == "recovered"
    assert result.used_fallback is False
    assert result.retries == 2


async def test_falls_back_when_primary_exhausted(monkeypatch, router):
    async def fake_acompletion(**kwargs):
        if kwargs["model"] == "groq/primary-model":
            raise RuntimeError("primary down")
        return _fake_response("from fallback")

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)

    result = await router.complete(_agent(), "q", temperature=0.7, max_tokens=100)

    assert result.content == "from fallback"
    assert result.used_fallback is True


async def test_all_models_fail_raises(monkeypatch, router):
    async def fake_acompletion(**kwargs):
        raise RuntimeError("everything is down")

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)

    with pytest.raises(RouterError):
        await router.complete(_agent(), "q", temperature=0.7, max_tokens=100)


async def test_json_mode_passes_response_format(monkeypatch, router):
    seen = {}

    async def fake_acompletion(**kwargs):
        seen.update(kwargs)
        return _fake_response("{}")

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)

    await router.complete(_agent(), "q", temperature=0.7, max_tokens=100, json_mode=True)
    assert seen["response_format"] == {"type": "json_object"}


async def test_openrouter_pins_host_and_reports_who_served(monkeypatch, router):
    seen = {}

    async def fake_acompletion(**kwargs):
        seen.update(kwargs)
        response = _fake_response("{}")
        response.provider = "DeepInfra"
        return response

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)
    agent = _agent().model_copy(update={
        "model": "openrouter/meta-llama/llama-3.1-8b-instruct", "fallback_model": None,
        "provider": "openrouter", "provider_routing": ("deepinfra",),
    })  # fmt: skip
    result = await router.complete(agent, "q", temperature=0.7, max_tokens=100)
    assert seen["extra_body"] == {
        "usage": {"include": True},
        "provider": {"order": ["deepinfra"], "allow_fallbacks": False},
    }
    assert result.served_by == "DeepInfra"


async def test_direct_provider_gets_no_openrouter_options(monkeypatch, router):
    seen = {}

    async def fake_acompletion(**kwargs):
        seen.update(kwargs)
        return _fake_response("{}")

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)
    result = await router.complete(_agent(), "q", temperature=0.7, max_tokens=100)
    assert "extra_body" not in seen and result.served_by is None


def _vertex_agent(**overrides) -> SystemConfig:
    return SystemConfig(
        agent_id=7, archetype="citoyen", provider="vertex", model="vertex/gemini-3.5-flash",
        system_prompt="Tu es un électeur.", **overrides,
    )  # fmt: skip


def _vertex_router(**settings) -> LiteLLMRouter:
    from src.settings import Settings

    values = {"vertex_api_key": "cle-test", "vertex_project": "projet-test"} | settings
    return LiteLLMRouter(settings=Settings(_env_file=None, **values), max_retries=3, base_delay=0.0)


async def test_vertex_model_calls_gemini_client_on_vertex_endpoint(monkeypatch):
    seen = {}

    async def fake_acompletion(**kwargs):
        seen.update(kwargs)
        return _fake_response("ok")

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)
    result = await _vertex_router().complete(
        _vertex_agent(reasoning_effort="minimal"), "q", temperature=0.7, max_tokens=100
    )

    assert seen["model"] == "gemini/gemini-3.5-flash"
    assert seen["api_key"] == "cle-test"
    assert seen["api_base"] == (
        "https://aiplatform.googleapis.com/v1/projects/projet-test/locations/global/publishers/google"
    )
    assert seen["reasoning_effort"] == "minimal"
    assert "extra_body" not in seen
    assert result.model == "vertex/gemini-3.5-flash"
    assert result.served_by == "vertex"


async def test_vertex_regional_location_uses_regional_host(monkeypatch):
    seen = {}

    async def fake_acompletion(**kwargs):
        seen.update(kwargs)
        return _fake_response("ok")

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)
    await _vertex_router(vertex_location="europe-west1").complete(
        _vertex_agent(), "q", temperature=0.7, max_tokens=100
    )

    assert seen["api_base"].startswith("https://europe-west1-aiplatform.googleapis.com/v1/")
    assert "/locations/europe-west1/" in seen["api_base"]
    assert "reasoning_effort" not in seen


async def test_vertex_without_key_fails_fast(monkeypatch):
    calls = 0

    async def fake_acompletion(**kwargs):
        nonlocal calls
        calls += 1
        return _fake_response("ok")

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)
    with pytest.raises(RouterError, match="VERTEX_API_KEY"):
        await _vertex_router(vertex_api_key=None).complete(
            _vertex_agent(), "q", temperature=0.7, max_tokens=100
        )
    assert calls == 0


async def test_vertex_gets_a_longer_retry_ladder(monkeypatch):
    from src.router.litellm_router import VERTEX_MIN_ATTEMPTS

    calls = 0

    async def fake_acompletion(**kwargs):
        nonlocal calls
        calls += 1
        if calls < VERTEX_MIN_ATTEMPTS:
            raise RuntimeError("429 Resource exhausted")
        return _fake_response("enfin")

    monkeypatch.setattr(litellm, "acompletion", fake_acompletion)
    result = await _vertex_router().complete(_vertex_agent(), "q", temperature=0.7, max_tokens=100)

    assert result.content == "enfin"
    assert result.retries == VERTEX_MIN_ATTEMPTS - 1


def test_backoff_is_capped():
    from src.router.litellm_router import MAX_BACKOFF_S

    router = LiteLLMRouter(settings=_dummy_settings(), base_delay=3.0)
    assert router._backoff(20) <= MAX_BACKOFF_S
