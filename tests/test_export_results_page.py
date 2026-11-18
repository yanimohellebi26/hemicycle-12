"""Export of the society pilot votes for the dashboard's Résultats tab."""

from __future__ import annotations

import json

import pytest
from scripts.export_results_page import export


def write_pass(d, citizens, rows):
    d.mkdir(parents=True)
    (d / "citoyens.json").write_text(json.dumps(citizens))
    (d / "reseaux.json").write_text(
        json.dumps({"paires_foyer": [{"a": 1, "b": 2, "lien": "conjoint"}]})
    )
    (d / "manifest.json").write_text(json.dumps({"tours": 2}))
    head = "run_id,modele,citoyen_id,agent_id,tour,statut,vote,reseau\n"
    (d / "reponses.csv").write_text(head + "".join(",".join(r) + "\n" for r in rows))


CIT = [{"agent_id": i, "citoyen_id": f"M1-0{i}", "menage_id": "M1", "repere": "x", "tranche_age": "18-34 ans",
        "statut_logement": "autre"} for i in (1, 2)]  # fmt: skip


def test_votes_are_coded_per_round_and_missing_answers_kept(tmp_path):
    write_pass(tmp_path / "p", CIT, [
        ["m__foyer", "m", "M1-01", "1", "0", "ok", "pour", "foyer"],
        ["m__foyer", "m", "M1-01", "1", "1", "manquant (router_error)", "", "foyer"],
        ["m__foyer", "m", "M1-02", "2", "0", "ok", "abstention", "foyer"],
        ["m__foyer", "m", "M1-02", "2", "1", "ok", "contre", "foyer"],
    ])  # fmt: skip
    data = export([tmp_path / "p"])
    assert data["runs"]["m__foyer"]["votes"] == {"1": "P-", "2": "AC"}
    assert data["paires"] == [{"a": 1, "b": 2, "lien": "conjoint"}]
    assert [c["foyer"] for c in data["citoyens"]] == ["M1", "M1"]


def test_passes_with_other_citizens_are_refused(tmp_path):
    write_pass(tmp_path / "a", CIT, [])
    write_pass(tmp_path / "b", CIT[::-1], [])
    with pytest.raises(SystemExit):
        export([tmp_path / "a", tmp_path / "b"])


def test_a_second_draw_of_the_same_run_is_kept_apart(tmp_path):
    row = ["m__foyer", "m", "M1-01", "1", "0", "ok", "pour", "foyer"]
    write_pass(tmp_path / "a", CIT, [row])
    write_pass(tmp_path / "b", CIT, [[*row[:6], "contre", "foyer"]])
    runs = export([tmp_path / "a", tmp_path / "b"])["runs"]
    assert runs["m__foyer"]["votes"] == {"1": "P-"}
    assert runs["m__foyer#2"] == {
        "passe": "b",
        "modele": "m",
        "reseau": "foyer",
        "votes": {"1": "C-"},
    }
