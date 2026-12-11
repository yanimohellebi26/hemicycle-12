"""Load and validate YAML config files into typed models (fail-fast at boundaries)."""

from __future__ import annotations

from pathlib import Path

import yaml

from src.models.debate import DebateConfig, SystemConfig

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def _read_yaml(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a mapping at top level of {path}")
    return data


def load_agents(path: Path | None = None) -> tuple[SystemConfig, ...]:
    """Load a nonempty population with unique positive identifiers."""
    data = _read_yaml(path or CONFIG_DIR / "agents.yaml")
    raw = data.get("agents", [])
    agents = tuple(SystemConfig(**entry) for entry in raw)

    ids = sorted(a.agent_id for a in agents)
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("agents.yaml must define a nonempty population with unique ids")
    return agents


def with_model(agent: SystemConfig, model: str, hosts: tuple[str, ...] = ()) -> SystemConfig:
    """Same commissioner (persona, system prompt), served by ``model`` with no fallback.

    ``hosts`` pins OpenRouter providers (e.g. ``("deepinfra",)``), without fallback.
    """
    return agent.model_copy(update={
        "model": model,
        "provider": model.split("/", 1)[0],
        "fallback_model": None,
        "json_mode": True,
        "prompt_suffix": "",
        "max_tokens": None,
        "provider_routing": hosts,
        "reasoning_effort": None,
    })


def load_topics(path: Path | None = None) -> dict[str, str]:
    """Return {topic_id: question}."""
    data = _read_yaml(path or CONFIG_DIR / "topics.yaml")
    return {t["id"]: t["question"] for t in data.get("topics", [])}


def build_debate_config(topic_id: str, **overrides) -> DebateConfig:
    """Construct a DebateConfig for a topic id, applying any overrides."""
    topics = load_topics()
    if topic_id not in topics:
        raise KeyError(f"Unknown topic_id {topic_id!r}; known: {sorted(topics)}")
    return DebateConfig(topic_id=topic_id, question=topics[topic_id], **overrides)
