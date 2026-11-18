"""Offline tests: article exposure before a vote, and its comparison with the control."""

from __future__ import annotations

import json

import pytest
from scripts.compare_exposure_pilots import merge
from scripts.run_exposure_pilot import article_block, parse_args, pick_articles, run_pilot
from src.analytics.exposure import clean_lead, mentions, shift, tally
from src.models.agent_response import AgentResponse
from src.models.debate import DebateConfig, DebateState, RoundState
from src.scraping.curated import load_article_set

from tests.test_society import couple


def one_round(votes: dict[int, tuple[str, int]], text: str = "avis") -> DebateState:
    responses = tuple(
        AgentResponse(agent_id=a, round=0, position=text, conviction_score=c, vote=v)
        for a, (v, c) in votes.items()
    )
    config = DebateConfig(topic_id="L3", question="Q ?", frame="panel_citoyen")
    return DebateState(debate_id="t", config=config, rounds=(RoundState(round_num=0, responses=responses),))


def test_clean_lead_drops_the_feed_signature():
    raw = "Un rapport publié. […] L\u2019article Titre est apparu en premier sur Contrepoints ."
    assert clean_lead(raw) == "Un rapport publié."
    assert clean_lead("mot " * 200, limit=50).endswith("…") and len(clean_lead("mot " * 200, 50)) <= 51
    assert clean_lead("") == ""
    assert clean_lead("Par Jeanne Martin , le Lundi 9 novembre 2026 à 06:05 Le texte.") == "Le texte."


def test_article_block_lists_media_title_and_lead():
    block = article_block([
        {"media_nom": "Le Monde", "titre": "Un titre", "chapo": "Un chapô."},
        {"media_nom": "Politis", "titre": "Sans chapô", "chapo": ""},
    ])  # fmt: skip
    assert block.splitlines() == [
        "Ces derniers jours, j'ai lu ces articles dans la presse :",
        "- Le Monde : « Un titre » Un chapô.",
        "- Politis : « Sans chapô »",
    ]


def test_shift_compares_each_citizen_with_the_control():
    household_of = {1: "A", 2: "A", 3: "B", 4: "B"}
    control = one_round({1: ("contre", 5), 2: ("contre", 5), 3: ("pour", 5), 4: ("abstention", 5)})
    treated = one_round({1: ("pour", 5), 2: ("contre", 10), 3: ("pour", 5), 4: ("pour", 10)})
    s = shift(treated, control, household_of, n_boot=200)
    assert (s["changements"], s["vers_pour"], s["vers_contre"]) == (2, 2, 0)
    assert s["ecart_pour"] == 0.5
    # (+1,0) + (-0,5) + 0 + (+1,0) = +1,5 sur 4 citoyens
    assert s["ecart_score"] == pytest.approx(0.375)
    assert s["ic95"][0] <= s["ecart_score"] <= s["ic95"][1]
    assert shift(control, control, household_of, n_boot=50)["changements"] == 0
    assert tally(treated)["part_pour_exprimes"] == 0.75


def test_mentions_counts_answers_naming_a_medium_read():
    state = one_round({1: ("pour", 5), 2: ("contre", 5)}, text="Comme le dit Le Monde, non.")
    assert mentions(state, ["Le Monde", "Politis"]) == 1.0
    assert mentions(state, ["Politis"]) == 0.0 and mentions(state, []) is None


@pytest.fixture
def world(tmp_path):
    pop_dir = tmp_path / "pop"
    pop_dir.mkdir()
    citizens = [p for h in range(1, 13) for p in couple(h)]
    (pop_dir / "citoyens.jsonl").write_text(
        "\n".join(c.model_dump_json() for c in citizens), encoding="utf-8"
    )
    corpus = tmp_path / "articles.jsonl"
    corpus.write_text("\n".join(
        json.dumps({"item_id": i, "summary": f"Chapô de {i}.", "media_nom": f"Média {i[:4]}",
                    "ligne": "centre", "famille": "f", "role": "reference"})
        for i in sorted(load_article_set().article_ids())
    ), encoding="utf-8")  # fmt: skip
    return ["--hors-ligne", "--citoyens", "16", "--population", str(pop_dir),
            "--collecte", str(corpus), "--articles", "2"]  # fmt: skip


async def test_exposure_pilot_offline_and_merge(world, tmp_path):
    out = await run_pilot(parse_args([*world, "--modeles", "qwen3-235b", "--sortie", str(tmp_path / "a")]))
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["appels"] == 4 * 16
    assert manifest["texte_ajoute_au_profil"]["temoin"] == ""
    assert manifest["texte_ajoute_au_profil"]["pour"].count("\n- ") == 2
    assert {a["sens"] for a in manifest["articles"]["contre"]} == {"contre"}
    summary = json.loads((out / "resume.json").read_text(encoding="utf-8"))["qwen3-235b"]
    assert summary["temoin"]["vs_temoin"] is None and summary["pour"]["vs_temoin"]["comparables"] == 16
    # Le routeur simulé ne lit pas le profil : mêmes votes dans toutes les conditions.
    assert summary["contre"]["vs_temoin"]["changements"] == 0
    assert "Articles lus" in (out / "rapport.md").read_text(encoding="utf-8")

    other = await run_pilot(parse_args([*world, "--modeles", "gpt-oss-120b", "--sortie", str(tmp_path / "b")]))
    meta, merged = merge([out, other])
    assert set(merged) == {"qwen3-235b", "gpt-oss-120b"} and meta["appels"] == 128
    with pytest.raises(SystemExit):
        merge([out, out])


def test_pick_articles_refuses_a_direction_with_too_few_articles():
    full = {"exposition": {"L1": [{"sens": "pour"}, {"sens": "contre"}, {"sens": "contre"}]}}
    assert pick_articles(full, "L1", ["temoin", "contre"], 2)["temoin"] == []
    with pytest.raises(SystemExit):
        pick_articles(full, "L1", ["pour"], 2)
    with pytest.raises(SystemExit):
        pick_articles(full, "L9", ["pour"], 1)


def test_mixed_conditions_alternate_the_first_articles_of_each_direction():
    full = {
        "exposition": {
            "L1": [{"sens": "pour", "id": "p1"}, {"sens": "contre", "id": "c1"},
                   {"sens": "pour", "id": "p2"}, {"sens": "contre", "id": "c2"},
                   {"sens": "pour", "id": "p3"}]
        }
    }  # fmt: skip
    picked = pick_articles(full, "L1", ["temoin", "pour", "mixte", "mixte_inverse"], 2)
    assert [a["id"] for a in picked["mixte"]] == ["p1", "c1"]
    assert [a["id"] for a in picked["mixte_inverse"]] == ["c1", "p1"]
    # Mêmes articles que les conditions pures, pour que les écarts restent comparables.
    four = pick_articles(full, "L1", ["mixte"], 4)["mixte"]
    assert [a["id"] for a in four] == ["p1", "c1", "p2", "c2"]
    with pytest.raises(SystemExit):
        pick_articles(full, "L1", ["mixte"], 3)
