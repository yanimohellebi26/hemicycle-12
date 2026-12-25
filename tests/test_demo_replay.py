"""Démo sans clé : enregistrement d'une séance, site statique, route de relecture."""

import json
from pathlib import Path

import pytest
import src.api.app as app_module
from fastapi.testclient import TestClient
from scripts.build_demo_site import (
    HTML_TAG,
    MIXED_SESSION,
    REPLAY_TAG,
    RESULTS,
    SESSION,
    STATIC_TAG,
    build,
    translate,
)
from scripts.record_demo import recompute, record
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


async def test_recompute_only_changes_the_metrics():
    data = json.loads(json.dumps(await record(DebateService(SplitRouter(), _agents(3)), "L1", 2)))
    stale = json.loads(json.dumps(data))
    for message in stale["messages"][:2]:
        message["metrics"]["rounds"] = []
    assert json.loads(json.dumps(recompute(stale))) == data


@pytest.mark.parametrize("name", [SESSION, MIXED_SESSION])
def test_published_session_metrics_match_the_code(name):
    """Les séances en ligne doivent être recalculées quand une mesure change."""
    session = json.loads((FRONTEND / name).read_text())
    assert json.loads(json.dumps(recompute(session))) == session


def test_published_sessions_are_labelled_by_what_was_played():
    single = json.loads((FRONTEND / SESSION).read_text())
    assert single["configuration"] == "A" and single["modele"]

    mixed = json.loads((FRONTEND / MIXED_SESSION).read_text())
    rounds = [m["round"] for m in mixed["messages"] if m["type"] == "round"]
    responses = [r for rs in rounds for r in rs["responses"]]
    assert mixed["configuration"] == "C" and mixed["modele"] is None
    assert len(responses) + sum(len(rs["failures"]) for rs in rounds) == 12 * len(rounds)
    assert not any(r["served"]["used_fallback"] for r in responses)
    assert len({r["served"]["model"] for r in responses}) == 12
    cites = [c for r in responses for c in r["rag_citations"]]
    assert cites and all(c["url"].startswith("https://") for c in cites if c["verbatim"])


def test_single_model_session_keeps_its_votes():
    session = json.loads((FRONTEND / SESSION).read_text())
    rounds = [m["metrics"]["rounds"][-1] for m in session["messages"] if m["type"] == "round"]
    assert len({json.dumps(r["votes"], sort_keys=True) for r in rounds}) == 1  # votes inchangés
    assert max(r["polarization"] for r in rounds) - min(r["polarization"] for r in rounds) < 0.05


def _sources(tmp_path: Path) -> tuple[Path, Path]:
    src, site = tmp_path / "frontend", tmp_path / "site"
    (site / "fonts").mkdir(parents=True)
    src.mkdir()
    for page in ("index.html", "projet.html"):
        (src / page).write_text(f"<!DOCTYPE html>\n{HTML_TAG}\n<head></head><body>{page}</body></html>\n")
    (src / SESSION).write_text('{"messages": []}')
    (src / MIXED_SESSION).write_text('{"messages": [1]}')
    (src / RESULTS).write_text('{"runs": {}}')
    (site / "index.html").write_text("<!DOCTYPE html>\n<html lang=\"fr\"><body>vitrine</body></html>\n")
    (site / "fonts" / "police.woff2").write_bytes(b"woff2")
    return src, site


def test_build_assembles_showcase_replay_and_static_dashboard(tmp_path):
    src, site = _sources(tmp_path)

    files = build(tmp_path / "dist", src, site)

    out = tmp_path / "dist"
    assert [f.relative_to(out).as_posix() for f in files] == [
        "fonts/police.woff2", "index.html", "projet.html", RESULTS, SESSION, MIXED_SESSION, "seance.html"]
    assert "vitrine" in (out / "index.html").read_text()
    assert REPLAY_TAG in (out / "seance.html").read_text()
    assert STATIC_TAG in (out / "projet.html").read_text()
    for page in ("seance.html", "projet.html"):  # aperçu de partage ajouté à la construction
        html = (out / page).read_text()
        assert f'<meta property="og:url" content="https://hemicycle-12.vercel.app/{page}">' in html
        assert html.count('name="description"') == 1
    assert (out / SESSION).read_text() == '{"messages": []}'
    assert (out / MIXED_SESSION).read_text() == '{"messages": [1]}'
    assert (out / RESULTS).read_text() == '{"runs": {}}'


@pytest.mark.parametrize("name", [SESSION, MIXED_SESSION])
def test_build_refuses_without_recorded_session(tmp_path, name):
    src, site = _sources(tmp_path)
    (src / name).unlink()
    with pytest.raises(SystemExit, match="record_demo"):
        build(tmp_path / "dist", src, site)


def test_live_page_can_be_switched_to_replay():
    html = (FRONTEND / "index.html").read_text()
    assert html.count(HTML_TAG) == 1  # sinon build_demo_site refuse de construire
    assert html.count("</head>") == 1
    assert 'dataset.mode === "relecture"' in html
    assert f'"{SESSION}"' in html and f'"{MIXED_SESSION}"' in html


def test_dashboard_can_be_switched_to_static():
    html = (FRONTEND / "projet.html").read_text()
    assert html.count(HTML_TAG) == 1
    assert html.count("</head>") == 1
    assert 'dataset.mode === "statique"' in html
    assert f'"{RESULTS}"' in html


def test_published_site_sources_exist():
    root = FRONTEND.parent
    for name in ("index.html", "mesure.html", "404.html", "robots.txt", "sitemap.xml", "og.png", "favicon.svg"):
        assert (root / "site" / name).exists(), name
    assert (FRONTEND / SESSION).exists() and (FRONTEND / RESULTS).exists()
    for name in (SESSION, MIXED_SESSION):
        session = json.loads((FRONTEND / name).read_text())
        assert [m["type"] for m in session["messages"]][-1] == "complete"


def test_english_pages_leave_no_french_behind(tmp_path):
    build(tmp_path)
    home, measure = (tmp_path / "en.html").read_text(), (tmp_path / "measure.html").read_text()
    assert '<html lang="en">' in home and '<html lang="en">' in measure
    assert 'href="measure.html"' in home and 'href="en.html"' in measure
    assert 'pour: "for", contre: "against"' in home  # l'affichage change, pas les valeurs des données
    assert not (tmp_path / "en.json").exists()


def test_untranslated_french_stops_the_build():
    words = {"fragments": {}, "textes": {"Bonjour à tous": "Hello everyone"}, "noms": []}
    assert translate({"p": "<p>Bonjour à tous</p>"}, words) == {"p": "<p>Hello everyone</p>"}
    with pytest.raises(SystemExit, match="non traduit : <p>Une phrase ajoutée"):
        translate({"p": "<p>Bonjour à tous</p>\n<p>Une phrase ajoutée</p>"}, words)
    with pytest.raises(SystemExit, match="absent des pages françaises"):
        translate({"p": "<p>Hello</p>"}, words)
    # Un commentaire ne doit pas masquer les lignes qui le suivent.
    with pytest.raises(SystemExit, match="Séance"):
        translate({"p": '<p>Bonjour à tous</p>\n// note\nlabel("Séance ouverte")'}, words)


@pytest.mark.parametrize("name", [SESSION, MIXED_SESSION])
def test_recorded_session_route(tmp_path, monkeypatch, name):
    client = TestClient(create_app(DebateService(SplitRouter(), _agents(2))))
    monkeypatch.setattr(app_module, "_RECORDED_SESSIONS", (tmp_path / SESSION, tmp_path / MIXED_SESSION))
    assert client.get(f"/{name}").status_code == 404

    (tmp_path / name).write_text('{"sujet": "L1"}')
    response = client.get(f"/{name}")
    assert response.status_code == 200
    assert response.json() == {"sujet": "L1"}
