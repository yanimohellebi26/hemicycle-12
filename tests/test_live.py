"""Séance en direct : déroulé, contrat, limites, pannes et repli sans clé (aucun appel réel)."""

import asyncio
import json
import random
import subprocess
import sys
import tomllib
import unicodedata
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from src.config_loader import load_agents, load_topics
from src.live.app import PATH, PER_DAY, PER_HOUR, create_live_app
from src.live.gemini import GeminiRouter
from src.live.limits import DAY, HOUR, LimitError, SessionLimiter
from src.live.session import MAX_FAILURES, play
from src.router.base import CompletionResult, RouterError

ROOT = Path(__file__).resolve().parents[1]
ENV = {"VERTEX_API_KEY": "cle-de-test", "VERTEX_PROJECT": "projet-de-test"}


def _answer(vote="pour", targets=()):
    return json.dumps({
        "agent_id": 99, "round": 7, "position": "Une position.", "conviction_score": 8,
        "target_agents": list(targets), "arguments": ["un argument"], "rag_citations": [],
        "vote": vote, "position_changed": False, "change_reason": None,
    })  # fmt: skip


class FakeRouter:
    def __init__(self, reply):
        self.reply, self.calls = reply, []

    async def complete(self, agent, prompt, *, temperature, max_tokens, json_mode=True):
        self.calls.append((agent.agent_id, prompt))
        content = self.reply(len(self.calls))
        if isinstance(content, Exception):
            raise content
        return CompletionResult(agent_id=agent.agent_id, model="faux", content=content, cost_usd=0.001)


async def _events(router, topic="L3", **kw):
    return [e async for e in play(router, load_agents(), topic, "faux", rng=random.Random(1), **kw)]


async def test_twelve_speak_in_turn_and_read_those_before_them():
    router = FakeRouter(lambda n: _answer("pour" if n % 2 else "contre"))
    events = await _events(router)

    order = events[0]["ordre"]
    assert sorted(order) == list(range(1, 13)) and order != sorted(order)
    assert [i for i, _ in router.calls] == order
    assert [e["type"] for e in events] == ["ouverture", *["parole", "reponse"] * 12, "cloture"]
    assert "DEJA DIT" not in router.calls[0][1]
    for k in range(1, 12):
        prompt = router.calls[k][1]
        assert all(f"Agent {i}:" in prompt for i in order[:k])
        assert f"Agent {order[k]}:" not in prompt
    # agent_id et round viennent du moteur, jamais du modèle
    assert [e["reponse"]["agent_id"] for e in events if e["type"] == "reponse"] == order
    final = events[-1]
    assert final["mesures"]["rounds"][0]["votes"] == {"pour": 6, "contre": 6, "abstention": 0}
    assert final["cout_usd"] == 0.012
    json.dumps(events)


async def test_invalid_json_gets_one_correction_then_counts_as_missing():
    router = FakeRouter(lambda n: "pas du JSON" if n <= 2 else _answer())
    events = await _events(router)
    assert len(router.calls) == 13
    assert [e["type"] for e in events].count("absence") == 1
    assert events[-1]["type"] == "cloture"
    assert events[-1]["mesures"]["rounds"][0]["missing_responses"] == 1


async def test_outage_stops_the_session_early():
    router = FakeRouter(lambda n: RouterError("HTTP 500"))
    events = await _events(router)
    assert len(router.calls) == MAX_FAILURES
    assert events[-1]["type"] == "erreur" and "500" not in events[-1]["message"]


async def test_deadline_ends_the_session():
    class Slow(FakeRouter):
        async def complete(self, *args, **kw):
            await asyncio.sleep(5)

    events = await _events(Slow(None), deadline_s=0.05)
    assert [e["type"] for e in events] == ["ouverture", "parole", "erreur"]


def test_limiter_by_visitor_and_by_day():
    now = [0.0]
    limiter = SessionLimiter(per_hour=2, per_day=3, clock=lambda: now[0])
    limiter.hit("a")
    limiter.hit("a")
    with pytest.raises(LimitError, match="en une heure") as hour:
        limiter.hit("a")
    assert 0 < hour.value.retry_after <= HOUR + 1
    limiter.hit("b")
    with pytest.raises(LimitError, match="aujourd'hui"):
        limiter.hit("c")
    now[0] = DAY + 1
    limiter.hit("a")


def test_default_limits_need_no_variable():
    assert (PER_HOUR, PER_DAY) == (3, 20)
    app = create_live_app(
        ENV,
        client_factory=lambda: httpx.AsyncClient(
            transport=httpx.MockTransport(lambda r: httpx.Response(403))
        ),
    )
    client = TestClient(app)
    codes = [
        client.post(
            PATH, json={"sujet": "L1"}, headers={"X-Vercel-Forwarded-For": f"9.9.9.{i}"}
        ).status_code
        for i in range(PER_DAY + 1)
    ]
    assert codes == [200] * PER_DAY + [429]


def _client(handler, env=ENV, limiter=None):
    app = create_live_app(
        env,
        limiter=limiter,
        client_factory=lambda: httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )
    return TestClient(app)


def test_route_streams_one_json_per_line_and_never_leaks_the_key():
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={
            "choices": [{"message": {"content": _answer()}}],
            "usage": {"prompt_tokens": 1000, "completion_tokens": 100, "total_tokens": 1100},
        })  # fmt: skip

    client = _client(handler)
    assert client.get(PATH).json() == {"disponible": True}
    response = client.post(PATH, json={"sujet": "L5"})
    assert response.status_code == 200
    events = [json.loads(line) for line in response.text.splitlines()]
    assert events[0]["modele"] == "gemini-3.5-flash" and events[-1]["type"] == "cloture"
    assert events[-1]["cout_usd"] == pytest.approx(12 * (1000 * 1.5e-6 + 100 * 9e-6))
    assert len(seen) == 12 and seen[0].headers["x-goog-api-key"] == ENV["VERTEX_API_KEY"]
    assert not any(secret in response.text for secret in ENV.values())


def test_without_key_the_route_says_so_and_calls_nothing():
    def handler(request):
        raise AssertionError("aucun appel attendu")

    client = _client(handler, env={})
    assert client.get(PATH).json() == {"disponible": False}
    response = client.post(PATH, json={"sujet": "L2"})
    assert response.status_code == 503 and response.json()["message"]


@pytest.mark.parametrize("body", [{"sujet": "L9"}, {}, {"sujet": "L2", "question": "texte libre"}])
def test_choice_is_closed(body):
    limiter = SessionLimiter(per_hour=1, per_day=1)
    assert _client(None, limiter=limiter).post(PATH, json=body).status_code == 422
    limiter.hit("testclient")  # une demande refusée n'a pas été comptée


def test_limit_answers_429_with_a_message():
    client = _client(lambda r: httpx.Response(403), limiter=SessionLimiter(per_hour=1, per_day=9))
    first = [json.loads(line) for line in client.post(PATH, json={"sujet": "L2"}).text.splitlines()]
    assert first[-1]["type"] == "erreur"
    second = client.post(PATH, json={"sujet": "L2"})
    assert second.status_code == 429 and int(second.headers["Retry-After"]) > 0


async def test_gemini_retries_a_busy_server_once(monkeypatch):
    monkeypatch.setattr("src.live.gemini.RETRY_WAIT_S", 0)
    codes = [429, 200]

    def handler(request):
        return httpx.Response(codes.pop(0), json={"choices": [{"message": {"content": "{}"}}]})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        router = GeminiRouter.from_env(ENV, http)
        result = await router.complete(load_agents()[0], "x", temperature=0, max_tokens=10)
    assert result.retries == 1 and codes == []


def test_live_function_needs_neither_litellm_nor_qdrant():
    """La fonction en ligne n'installe que api/requirements.txt."""
    code = (
        "import sys; sys.path.insert(0, 'api'); import direct; "
        "print([m for m in ('litellm', 'qdrant_client', 'sklearn', 'sqlalchemy') if m in sys.modules])"
    )
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "[]"


def test_online_versions_are_the_tested_ones():
    """api/requirements.txt donne les versions d'uv.lock, dépendances indirectes comprises."""
    lock = tomllib.loads((ROOT / "uv.lock").read_text())["package"]
    packages = {p["name"]: p for p in lock}
    lines = (ROOT / "api" / "requirements.txt").read_text().splitlines()
    pinned = dict(line.split("==") for line in lines if line and not line.startswith("#"))
    assert pinned == {name: packages[name]["version"] for name in pinned}
    needed = {d["name"] for name in pinned for d in packages[name].get("dependencies", [])}
    assert needed <= pinned.keys()


def test_page_shows_the_questions_sent_to_the_model():
    """Le site affiche les questions avec leurs accents ; le texte doit rester le même."""
    html = (ROOT / "site" / "index.html").read_text()
    plain = unicodedata.normalize("NFD", html).encode("ascii", "ignore").decode()
    for topic_id, question in load_topics().items():
        assert question in plain, topic_id
