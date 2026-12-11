"""Tests for YAML config loading and validation."""

from src.config_loader import build_debate_config, load_agents, load_topics, with_model
from src.models.agent_response import NUM_AGENTS


def test_with_model_keeps_persona_and_drops_fallback():
    agent = load_agents()[0]
    copy = with_model(agent, "openrouter/qwen/qwen3-235b-a22b-2507", ("deepinfra",))
    assert (copy.agent_id, copy.archetype) == (agent.agent_id, agent.archetype)
    assert copy.model == "openrouter/qwen/qwen3-235b-a22b-2507"
    assert copy.provider == "openrouter"
    assert copy.fallback_model is None
    assert copy.provider_routing == ("deepinfra",)
    assert agent.model != copy.model  # the loaded config is not mutated


def test_loads_all_twelve_agents():
    agents = load_agents()
    assert len(agents) == NUM_AGENTS
    assert sorted(a.agent_id for a in agents) == list(range(1, NUM_AGENTS + 1))


def test_local_agents_have_fallback():
    # Every local agent needs an API fallback for the API-only start.
    for agent in load_agents():
        if agent.is_local:
            assert agent.fallback_model, f"agent {agent.agent_id} missing fallback"


def test_topics_loaded():
    topics = load_topics()
    assert set(topics) == {"L1", "L2", "L3", "L4", "L5"}


def test_build_debate_config_resolves_question():
    cfg = build_debate_config("L1", use_rag=True)
    assert cfg.topic_id == "L1"
    assert cfg.question.startswith("Faut-il adopter la loi abrogeant la retraite")
    assert cfg.use_rag is True
