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
