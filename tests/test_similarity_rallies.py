"""Rally rates split by kinship and profile similarity."""

from __future__ import annotations

import json

from scripts.similarity_rallies import rallies


def test_rallies_are_split_into_kin_similar_and_different_strangers(tmp_path):
    base = {"statut_logement": "propriétaire", "tranche_age": "18-34 ans", "diplome": "supérieur"}
    cit = [
        {"agent_id": 1, "menage_id": "A", **base},
        {"agent_id": 2, "menage_id": "A", **base},
        {"agent_id": 3, "menage_id": "B", **base},
        {"agent_id": 4, "menage_id": "C", **base, "diplome": "aucun"},
    ]
    (tmp_path / "citoyens.json").write_text(json.dumps(cit))
    net = {"1": {"lus": [2, 3, 4], "liens": {}}}
    (tmp_path / "reseaux.json").write_text(json.dumps({"reseaux": {"foyer": net}}))
    rows = ["run_id,agent_id,tour,statut,vote"]
    votes = {
        1: ("pour", "contre"),
        2: ("contre", "contre"),
        3: ("contre", "contre"),
        4: ("abstention", "abstention"),
    }
    for a, (v0, v1) in votes.items():
        rows += [f"m__foyer,{a},0,ok,{v0}", f"m__foyer,{a},1,ok,{v1}"]
    (tmp_path / "reponses.csv").write_text("\n".join(rows) + "\n")
    assert rallies(tmp_path) == {"m__foyer": {
        "proche": (1, 1), "inconnu semblable": (1, 1), "inconnu différent": (0, 1)}}  # fmt: skip
