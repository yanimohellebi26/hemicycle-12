"""Référence humaine (config/reference_humaine.yaml) et panels configurables (config/panels.yaml)."""

from __future__ import annotations

from pathlib import Path

import pytest
from src.analytics.human_baseline import (
    compare_models,
    load_reference,
    opinion_gap,
    participation_gap,
    poll_by_age,
    render_markdown,
)
from src.population.agents import PanelModel, citizen_agents, load_panel

ROOT = Path(__file__).resolve().parents[1]
REF = {
    "passage_ages": {"elabe": {"18-34 ans": {"18-24 ans": 0.5, "25-34 ans": 0.5},
                               "35-59 ans": {"35-49 ans": 1.0}, "60 ans et plus": {"65 ans et plus": 1.0}}},
    "opinion": {"L1": {"principale": "s1", "sondages": {"s1": {
        "institut": "Test", "terrain": "2025", "question": "Q ?", "correspondance": "approchée",
        "favorable": 60, "oppose": 40,
        "par_age": {"18-24 ans": {"favorable": 80, "oppose": 20}, "25-34 ans": {"favorable": 60, "oppose": 40},
                    "35-49 ans": {"favorable": 50, "oppose": 50}, "65 ans et plus": {"favorable": 20, "oppose": 80}},
    }}}},
    "participation": {
        "source": {"titre": "Insee"},
        "abstention_presidentielle_t1": {"ensemble": 22.0, "par_tranche_pilote": {
            "18-34 ans": 30.0, "35-59 ans": 18.0, "60 ans et plus": 21.0}},
        "abstention_systematique_2022": {"par_diplome_pilote": {
            "sans diplôme ou brevet": 30.0, "CAP, BEP ou bac": 17.0, "supérieur": 9.5}},
    },
}  # fmt: skip
CITIZENS = {
    "a": {"tranche_age": "18-34 ans", "diplome": "supérieur"},
    "b": {"tranche_age": "18-34 ans", "diplome": "sans diplôme ou brevet"},
    "c": {"tranche_age": "60 ans et plus", "diplome": "sans diplôme ou brevet"},
    "d": {"tranche_age": "60 ans et plus", "diplome": "supérieur"},
}


def test_poll_by_age_weights_survey_bands():
    poll = REF["opinion"]["L1"]["sondages"]["s1"]
    assert poll_by_age(poll, REF["passage_ages"]["elabe"]) == {
        "18-34 ans": 70.0, "35-59 ans": 50.0, "60 ans et plus": 20.0,
    }  # fmt: skip


def test_opinion_gap_ignores_abstention_and_compares_age_order():
    votes = [("a", "pour"), ("b", "abstention"), ("c", "contre"), ("d", "contre")]
    gap = opinion_gap(votes, CITIZENS, REF, "L1")
    assert gap["modele_pour_exprimes"] == pytest.approx(33.3)  # 1 pour / 3 exprimés
    assert gap["reference_favorables"] == 60.0
    assert gap["ecart_points"] == pytest.approx(-26.7)
    assert gap["par_age"]["18-34 ans"] == {"modele": 100.0, "reference": 70.0, "ecart": 30.0, "exprimes": 1}
    assert gap["par_age"]["35-59 ans"]["ecart"] is None
    assert gap["meme_ordre_des_ages"] is True  # jeunes plus favorables, comme les Français
    assert opinion_gap(votes, CITIZENS, REF, "L9") is None


def test_participation_gap_and_diploma_gradient():
    gap = participation_gap(
        [("a", "pour"), ("b", "abstention"), ("c", "abstention"), ("d", "pour")], CITIZENS, REF
    )
    assert gap["abstention_modele"] == 50.0 and gap["ecart_points"] == 28.0
    assert gap["gradient_diplome"] == "comme les Français"
    assert participation_gap([("a", "abstention"), ("b", "pour")], CITIZENS, REF)[
        "gradient_diplome"
    ] == "inversé"
    assert participation_gap([("a", "pour"), ("b", "pour")], CITIZENS, REF)[
        "gradient_diplome"
    ] == "aucun"


def test_compare_models_pools_runs_and_renders():
    result = compare_models(
        {"x/m1": [{"a": "pour", "c": "contre"}, {"a": "pour", "c": "pour"}]}, CITIZENS, REF, "L1"
    )
    assert result["modeles"]["x/m1"]["opinion"]["exprimes"] == 4
    assert result["sondage"]["reference_favorables"] == 60.0
    assert "Écart aux Français" in "\n".join(render_markdown(result))


def test_reference_file_is_consistent():
    ref = load_reference()
    for sujet, measure in ref["opinion"].items():
        assert measure["principale"] in measure["sondages"], sujet
        for poll in measure["sondages"].values():
            assert poll["correspondance"] in ("approchée", "composante")
            assert 0 < poll["favorable"] + poll["oppose"] <= 100
            assert poll["url"].startswith("https://")


def test_panels_load_with_unique_run_names_and_pinned_hosts():
    small = load_panel(ROOT / "config" / "panels.yaml", "petits_modeles")
    assert len({pm.slug for pm in small}) == len(small)
    assert len({pm.identifiant for pm in small}) == len(small)  # même modèle, deux hébergeurs
    assert all(pm.hebergeurs for pm in small)
    assert [pm.slug for pm in load_panel(ROOT / "config" / "panels.yaml", "defaut")][:2] == [
        "openai",
        "anthropic",
    ]
    with pytest.raises(KeyError):
        load_panel(ROOT / "config" / "panels.yaml", "inconnu")


def test_pinned_host_reaches_agent_config():
    from src.population.profiles import Citizen

    c = Citizen(citizen_id="M1-01", menage_id="M1", age=40, electeur=True, poids=1.0,
                attributs={}, codes={"SEXE": "1", "DIPL": "17"})  # fmt: skip
    pm = PanelModel(model="openrouter/x/y", provider="openrouter", origine="US",
                    hebergeurs=("deepinfra",))  # fmt: skip
    (agent,) = citizen_agents([c], {c.citizen_id: c}, [pm])
    assert agent.provider_routing == ("deepinfra",)
    assert pm.identifiant == "openrouter/x/y@deepinfra"
