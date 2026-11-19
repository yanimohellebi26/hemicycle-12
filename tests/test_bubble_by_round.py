"""Bubble measures per round: vote share, agreement with readers, gaps between groups."""

from __future__ import annotations

import json

from scripts.bubble_by_round import bubble


def test_bubble_measures_agreement_and_group_gaps_per_round(tmp_path):
    def who(i, logement, age, dipl):
        return {"agent_id": i, "statut_logement": logement, "tranche_age": age, "diplome": dipl}

    cit = [who(1, "propriétaire", "60 ans et plus", "supérieur"), who(2, "propriétaire", "60 ans et plus", "aucun"),
           who(3, "autre", "18-34 ans", "aucun"), who(4, "autre", "35-59 ans", "aucun")]  # fmt: skip
    (tmp_path / "citoyens.json").write_text(json.dumps(cit))
    net = {"1": {"lus": [2]}, "2": {"lus": [1]}, "3": {"lus": [4]}, "4": {"lus": [3]}}
    (tmp_path / "reseaux.json").write_text(json.dumps({"reseaux": {"semblables": net}}))
    rounds = {
        1: ("pour", "pour"),
        2: ("contre", "pour"),
        3: ("pour", "contre"),
        4: ("contre", "contre"),
    }
    rows = ["run_id,agent_id,tour,statut,vote"]
    for a, (v0, v1) in rounds.items():
        rows += [f"m__semblables,{a},0,ok,{v0}", f"m__semblables,{a},1,ok,{v1}"]
    (tmp_path / "reponses.csv").write_text("\n".join(rows) + "\n")
    t0, t1 = bubble(tmp_path)["m__semblables"]
    assert (t0["pour"], t0["accord_lus"], t0["ecarts"]["logement"]) == (50, 0, 0)
    assert (t1["pour"], t1["accord_lus"], t1["ecarts"]["logement"]) == (50, 100, 100)
    # Âge : 60 ans et plus (1, 2) contre 18-34 ans (3) seulement ; 35-59 ans exclus.
    assert t1["ecarts"]["âge"] == 100
    assert t1["ecarts"]["diplôme"] == 66.7
