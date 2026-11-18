"""Tests of the read-only project API behind the /projet dashboard (temporary file tree)."""

from __future__ import annotations

import json

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from src.api.project import ProjectPaths, build_project_router
from src.population.profiles import Citizen

CATALOG = """medias:
  - slug: lemonde
    nom: "Le Monde"
    flux: "https://www.lemonde.fr/politique/rss_full.xml"
    famille: presse_quotidienne_nationale
    ligne: "centre-gauche"
    proprietaire: "Groupe Le Monde"
    payant: partiel
    role: reference
"""


def citizen(i: int, *, sexe: str, age: int, voter: bool, dipl: str) -> Citizen:
    return Citizen(
        citizen_id=f"M{i:05d}-01", menage_id=f"M{i:05d}", age=age, electeur=voter, poids=1.0,
        attributs={"territoire": {"Région du lieu de résidence": "Hauts-de-France"},
                   "etudes": {"Diplôme le plus élevé": "Licence"}},
        codes={"SEXE": sexe, "DIPL": dipl, "TACT": "11", "STOCD": "10"},
    )  # fmt: skip


def write_json(path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


@pytest.fixture
def client(tmp_path):
    pilot = tmp_path / "runs" / "pilote_citoyens" / "20260101_000000"
    write_json(pilot / "plan.json", {
        "debut": "2026-01-01T00:00:00+00:00", "mode": "appels_reels", "sujet": "L1", "question": "Q ?",
        "tours": 2, "n_citoyens": 2, "runs": {"homogene_openai": ["openai/gpt-5-mini"]}, "indisponibles": {},
    })  # fmt: skip
    write_json(pilot / "citoyens.json", [
        {"agent_id": 1, "citoyen_id": "M00001-01", "repere": "femme, 30 ans, Nord", "sexe": "femme",
         "tranche_age": "18-34 ans", "diplome": "supérieur", "activite": "en emploi", "statut_logement": "autre", "recit": "…"},
        {"agent_id": 2, "citoyen_id": "M00002-01", "repere": "homme, 70 ans, Nord", "sexe": "homme",
         "tranche_age": "60 ans et plus", "diplome": "CAP, BEP ou bac", "activite": "retraité", "statut_logement": "propriétaire", "recit": "…"},
    ])  # fmt: skip
    round0 = {
        "round_num": 0, "breaking_news": None,
        "responses": [{"agent_id": 1, "round": 0, "position": "Je suis pour.", "conviction_score": 7,
                       "target_agents": [], "arguments": ["argument"], "rag_citations": [], "vote": "pour",
                       "position_changed": False, "change_reason": None}],
        "failures": [{"agent_id": 2, "round": 0, "reason": "router_error", "attempts": 1}],
    }  # fmt: skip
    (pilot / "homogene_openai.rounds.jsonl").write_text(json.dumps(round0) + "\n", encoding="utf-8")
    write_json(tmp_path / "runs" / "pilote_citoyens" / "synthese_20260101.json", {"passes": ["x"]})

    pop = tmp_path / "data" / "population" / "pop1"
    write_json(pop / "manifest.json", {"effectifs": {"personnes": 3, "electeurs_potentiels": 2, "menages": 3},
                                       "ecart_au_recensement_variation_totale": {"SEXE": {"ensemble": 0.1, "electeurs": 0.2}}})  # fmt: skip
    people = [citizen(1, sexe="2", age=30, voter=True, dipl="17"), citizen(2, sexe="1", age=70, voter=True, dipl="13"),
              citizen(3, sexe="2", age=10, voter=False, dipl="ZZ")]  # fmt: skip
    (pop / "citoyens.jsonl").write_text(
        "\n".join(c.model_dump_json() for c in people) + "\n", encoding="utf-8"
    )

    write_json(tmp_path / "data" / "programmes" / "manifest.json", [
        {"slug": "lfi", "candidat": "A", "parti": "P", "titre": "T", "date_document": "2026-11-06",
         "statut_programme": "programme 2027 complet", "caracteres": 100, "documents": [{"url": "https://x.example"}]},
    ])  # fmt: skip

    medias = tmp_path / "data" / "medias"
    medias.mkdir(parents=True)
    articles = [
        {"media": "lemonde", "media_nom": "Le Monde", "famille": "presse_quotidienne_nationale", "role": "reference",
         "title": "Retraites : le débat", "link": "https://x.example/1", "published": "2026-11-13T10:00:00+00:00",
         "collected_at": "2026-11-13T12:00:00+00:00", "summary": "…"},
        {"media": "lemonde", "media_nom": "Le Monde", "famille": "presse_quotidienne_nationale", "role": "reference",
         "title": "Article programmé", "link": "https://x.example/2", "published": "2026-11-20T10:00:00+00:00",
         "collected_at": "2026-11-13T09:00:00+00:00", "summary": "…"},
    ]  # fmt: skip
    (medias / "articles.jsonl").write_text(
        "\n".join(json.dumps(a) for a in articles) + "\n", encoding="utf-8"
    )
    write_json(
        medias / "runs" / "20261113T120000Z.json",
        {"collected_at": "2026-11-13T12:00:00+00:00", "new_items": 2, "errors": []},
    )
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "medias.yaml").write_text(CATALOG, encoding="utf-8")

    app = FastAPI()
    app.include_router(build_project_router(ProjectPaths(tmp_path)))
    return TestClient(app)


def test_overview(client):
    d = client.get("/api/vue-ensemble").json()
    assert d["populations"][0]["personnes"] == 3
    assert d["programmes"] == {"candidats": 1, "par_statut": {"Programme 2027 complet": 1}}
    assert d["medias"]["sources"] == 1 and d["medias"]["articles"] == 2
    assert d["pilotes"]["en_cours"] == ["20260101_000000"]
    assert d["syntheses"] == ["synthese_20260101"]
    assert client.get("/api/syntheses").json() == ["synthese_20260101"]
    assert client.get("/api/syntheses/synthese_20260101").json() == {"passes": ["x"]}


def test_running_pilot_detail(client):
    d = client.get("/api/pilotes/20260101_000000").json()
    assert d["statut"] == "en cours" and d["tours"] == 2
    run = d["detail_runs"]["homogene_openai"]
    assert run["modele"] == "openai/gpt-5-mini"
    assert run["tours"] == [{"tour": 0, "pour": 1, "contre": 0, "abstention": 0, "manquantes": 1}]
    assert run["agents"]["1"]["votes"] == {"0": "pour"}
    assert run["agents"]["2"]["votes"] == {"0": None}


def test_population_and_profiles(client):
    d = client.get("/api/populations/pop1?champ=electeurs").json()
    assert d["n"] == 2
    assert [x["modalite"] for x in d["diplome_groupe"]] == [
        "sans diplôme ou brevet",
        "CAP, BEP ou bac",
        "supérieur",
    ]
    everyone = client.get("/api/populations/pop1?champ=ensemble").json()
    assert everyone["n"] == 3 and everyone["age"][0] == {"modalite": "0-17 ans", "effectif": 1}
    page = client.get("/api/populations/pop1/citoyens?sexe=femme").json()
    assert page["total"] == 2 and page["citoyens"][0]["recit"].startswith("J'ai")
    assert client.get("/api/populations/pop1?champ=autre").status_code == 422


def test_programmes_and_medias(client):
    (p,) = client.get("/api/programmes").json()
    assert p["sources"] == ["https://x.example"] and p["documents"] == 1
    m = client.get("/api/medias").json()
    assert m["sources"][0]["articles"] == 2 and m["collectes"][0]["nouveaux"] == 2
    titles = [a["title"] for a in client.get("/api/medias/articles").json()]
    assert titles == [
        "Retraites : le débat",
        "Article programmé",
    ]  # article futur classé à sa collecte
    assert [a["title"] for a in client.get("/api/medias/articles?q=retraites").json()] == [
        "Retraites : le débat"
    ]


@pytest.mark.parametrize("path", [
    "/api/pilotes/..", "/api/pilotes/inexistant", "/api/pilotes/a%2F..%2F..", "/api/syntheses/..",
    "/api/populations/..%2F..", "/api/populations/inconnue",
])  # fmt: skip
def test_unknown_or_unsafe_names_are_404(client, path):
    assert client.get(path).status_code == 404


def test_society_results_are_served_once_exported(client, tmp_path):
    assert client.get("/api/resultats/societe").status_code == 404
    write_json(
        tmp_path / "frontend" / "resultats_societe.json",
        {"runs": {"m__foyer": {"votes": {"1": "PC"}}}},
    )
    assert client.get("/api/resultats/societe").json()["runs"]["m__foyer"]["votes"] == {"1": "PC"}
