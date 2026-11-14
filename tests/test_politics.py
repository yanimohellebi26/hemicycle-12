"""Ancrage politique : vote au 1er tour 2022 tiré selon l'âge et le diplôme."""

from __future__ import annotations

import pytest
from src.analytics.human_baseline import load_reference, opinion_by_electorate
from src.population.agents import PanelModel, citizen_agents
from src.population.politics import (
    anchor_sentence,
    ipsos_age_band,
    load_anchor_config,
    political_anchors,
    vote_distribution,
)
from src.population.profiles import Citizen

CFG = load_anchor_config()


def citizen(cid: str, age: int, dipl: str, sexe: str = "1") -> Citizen:
    return Citizen(citizen_id=cid, menage_id=cid, age=age, electeur=True, poids=1.0,
                   attributs={}, codes={"SEXE": sexe, "DIPL": dipl})  # fmt: skip


def test_config_rows_sum_to_about_100():
    for table in (CFG["exprimes"]["par_age"], CFG["exprimes"]["par_diplome"]):
        for row in table.values():
            assert len(row) == len(CFG["choix"])
            assert 97 <= sum(row) <= 103
    assert set(CFG["libelles"]) == set(CFG["choix"])


def test_distribution_is_a_probability_and_follows_age_and_diploma():
    old_low = vote_distribution(75, "02", CFG)
    young_high = vote_distribution(28, "18", CFG)
    for d in (old_low, young_high):
        assert sum(d.values()) == pytest.approx(1.0)
        assert all(p >= 0 for p in d.values())
    assert old_low["macron"] > young_high["macron"]
    assert young_high["melenchon"] > old_low["melenchon"]
    assert young_high["abstention"] > old_low["abstention"]  # 25-34 ans : 46 %
    assert ipsos_age_band(24) == "18-24 ans" and ipsos_age_band(70) == "70 ans et plus"


def test_anchors_are_reproducible_and_independent_of_order():
    people = [citizen(f"c{i}", 20 + i, "14") for i in range(30)]
    a = political_anchors(people, 42, CFG)
    assert a == political_anchors(list(reversed(people)), 42, CFG)
    assert a != political_anchors(people, 7, CFG)


def test_anchor_reaches_prompt():
    c = citizen("c1", 40, "16", sexe="2")
    pm = PanelModel(model="m", provider="p", origine="US")
    sentence = anchor_sentence("abstention", True, CFG)
    assert "allée voter" in sentence
    (agent,) = citizen_agents([c], {"c1": c}, [pm], complements={"c1": sentence})
    assert agent.system_prompt.rstrip().endswith(sentence)
    assert "Marine Le Pen" in anchor_sentence("le_pen", False, CFG)


def test_opinion_by_electorate_compares_to_poll():
    votes = [("a", "pour"), ("b", "contre"), ("c", "pour"), ("d", "abstention")]
    electorate = {"a": "macron", "b": "macron", "c": "le_pen", "d": "le_pen"}
    out = opinion_by_electorate(votes, electorate, load_reference(), "L1")
    assert out["par_electorat"]["macron"]["modele"] == 50.0
    assert out["par_electorat"]["le_pen"]["exprimes"] == 1
    assert out["par_electorat"]["macron"]["reference"] == pytest.approx(27.3, abs=0.1)
    assert out["erreur_moyenne_electorat"] is not None


def test_attitudes_config_is_complete_and_never_leaks_target():
    from src.population.politics import attitudes_for, load_attitudes

    att = load_attitudes()
    rows = {"ensemble", "gauche", "ps", "melenchon", "jadot", "macron", "pecresse", "le_pen",
            "zemmour", "abstention"}  # fmt: skip
    for a in att["attitudes"].values():
        assert set(a["part_oui"]) == rows
        assert all(0 <= v <= 100 for v in a["part_oui"].values())
        assert a["domaine"] in att["sources"]
    # Tout choix de 2022 a une ligne, directe ou par repli.
    assert all(c in rows or att["repli"][c] in rows for c in CFG["choix"])
    every = attitudes_for("L1", att)
    others = attitudes_for("L1", att, domaines="autres")
    assert len(others) < len(every)
    assert all(a["domaine"] != "retraites" for a in others.values())
    assert all(a["domaine"] != "immigration" for a in attitudes_for("L3", att, domaines="autres").values())  # fmt: skip


def test_opinions_follow_electorate_shares_and_are_reproducible():
    from src.population.politics import (
        attitudes_for,
        draw_opinions,
        load_attitudes,
        opinions_sentence,
        stats_sentence,
    )

    att = load_attitudes()
    q = attitudes_for("L1", att)
    anchors = {f"c{i}": "le_pen" for i in range(400)} | {f"m{i}": "melenchon" for i in range(400)}
    drawn = draw_opinions(anchors, 42, q, att)
    assert drawn == draw_opinions(anchors, 42, q, att)
    share = lambda prefix: sum(o["trop_immigres"] for c, o in drawn.items() if c[0] == prefix) / 400  # noqa: E731
    assert share("c") == pytest.approx(0.92, abs=0.05)
    assert share("m") == pytest.approx(0.39, abs=0.08)
    # Repli : un électeur de Hidalgo reçoit la ligne « ps ».
    assert "39 % trouvent qu'il y a trop d'immigrés" in stats_sentence("hidalgo", q, att)
    assert "n'ont pas voté" in stats_sentence("abstention", q, att)
    text = opinions_sentence(drawn["c0"], q)
    assert text.count("Je ") + text.count("J'") == len(q)
