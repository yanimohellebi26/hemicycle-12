"""Démo sans clé : enregistrement d'une séance, site statique, route de relecture."""

import json
from pathlib import Path

import pytest
import src.api.app as app_module
from fastapi.testclient import TestClient
from scripts.build_demo_site import HTML_TAG, REPLAY_TAG, SESSION, build
from scripts.record_demo import record
from src.api import DebateService, create_app
from src.config_loader import load_topics
from src.models.debate import SystemConfig
from src.router.base import CompletionResult

FRONTEND = Path(__file__).resolve().parents[1] / "frontend"


def _agents(n: int) -> list[SystemConfig]:
    return [
        SystemConfig(agent_id=i, archetype=f"Agent {i}", provider="fake", model="fake/model",
                     is_local=False, system_prompt=f"persona {i}")
        for i in range(1, n + 1)
    ]  # fmt: skip


class SplitRouter:
    """L'agent 1 vote contre, les autres pour : pas de consensus, tous les tours sont joués."""

    async def complete(self, agent, prompt, *, temperature, max_tokens, json_mode=True):
        content = json.dumps({
            "agent_id": agent.agent_id, "round": 0, "position": f"position {agent.agent_id}",
            "conviction_score": 6, "target_agents": [], "arguments": ["a"], "rag_citations": [],
            "vote": "contre" if agent.agent_id == 1 else "pour", "position_changed": False,
            "change_reason": None,
        })  # fmt: skip
        return CompletionResult(agent_id=agent.agent_id, model="fake", content=content)


async def test_record_keeps_every_broadcast_message_with_elapsed_time():
    data = await record(DebateService(SplitRouter(), _agents(3)), "L1", 2)

    messages = data["messages"]
    assert [m["type"] for m in messages] == ["round", "round", "complete"]
    assert [m["round_num"] for m in messages[:2]] == [0, 1]
    assert all(len(m["round"]["responses"]) == 3 for m in messages[:2])
    times = [m["t"] for m in messages]
    assert times == sorted(times) and data["duree_s"] == times[-1]
    assert data["sujet"] == "L1" and data["question"] == load_topics()["L1"]
    assert [a["agent_id"] for a in data["agents"]] == [1, 2, 3]
    json.dumps(data)  # sérialisable tel quel


def test_build_forces_replay_mode_and_copies_the_session(tmp_path):
    src = tmp_path / "frontend"
    src.mkdir()
    (src / "index.html").write_text(f"<!DOCTYPE html>\n{HTML_TAG}\n<body></body></html>\n")
    (src / SESSION).write_text('{"messages": []}')

    files = build(tmp_path / "site", src)

    assert [f.name for f in files] == ["index.html", SESSION]
    assert REPLAY_TAG in files[0].read_text()
    assert files[1].read_text() == '{"messages": []}'


def test_build_refuses_without_recorded_session(tmp_path):
    (tmp_path / "index.html").write_text(HTML_TAG)
    with pytest.raises(SystemExit, match="record_demo"):
        build(tmp_path / "site", tmp_path)


def test_live_page_can_be_switched_to_replay():
    html = (FRONTEND / "index.html").read_text()
    assert html.count(HTML_TAG) == 1  # sinon build_demo_site refuse de construire
    assert 'dataset.mode === "relecture"' in html
    assert f'"{SESSION}"' in html


def test_recorded_session_route(tmp_path, monkeypatch):
    client = TestClient(create_app(DebateService(SplitRouter(), _agents(2))))
    monkeypatch.setattr(app_module, "_RECORDED_SESSION", tmp_path / SESSION)
    assert client.get(f"/{SESSION}").status_code == 404

    (tmp_path / SESSION).write_text('{"sujet": "L1"}')
    response = client.get(f"/{SESSION}")
    assert response.status_code == 200
    assert response.json() == {"sujet": "L1"}
