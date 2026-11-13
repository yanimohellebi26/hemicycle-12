"""Offline tests for the census-based citizen generator (tiny synthetic census file)."""

from __future__ import annotations

import csv
import io
import zipfile

import pytest
from src.population.census import load_codebook, sample_households
from src.population.profiles import build_citizens, compare_marginals
from src.population.render import render_fiche, render_recit

HEADER = [
    "CANTVILLE", "NUMMI", "IPONDI", "DEPT", "REGION", "SEXE", "AGEREV", "AGEREVQ", "INATC",
    "IMMI", "GS", "DIPL", "TACT", "STOCD", "STAT_CONJ", "NUMF", "LIENF", "LPRM", "INPER",
]  # fmt: skip


def person(cant, nummi, w, dept, sexe, age, inatc, numf, lienf, lprm, inper, conj="6"):
    return {
        "CANTVILLE": cant, "NUMMI": nummi, "IPONDI": str(w), "DEPT": dept, "REGION": "32",
        "SEXE": sexe, "AGEREV": f"{age:03d}", "AGEREVQ": f"{age // 5 * 5:03d}", "INATC": inatc,
        "IMMI": "2", "GS": "Z", "DIPL": "13", "TACT": "11", "STOCD": "10", "STAT_CONJ": conj,
        "NUMF": numf, "LIENF": lienf, "LPRM": lprm, "INPER": inper,
    }  # fmt: skip


ROWS = [
    # H1, Lille: couple (épouse étrangère), deux enfants, mère de la personne de référence.
    person("5901", "1", 2.0, "59", "1", 40, "1", "1", "1", "1", "5", conj="1"),
    person("5901", "1", 2.0, "59", "2", 38, "2", "1", "2", "2", "5", conj="1"),
    person("5901", "1", 2.0, "59", "1", 16, "1", "1", "3", "3", "5"),
    person("5901", "1", 2.0, "59", "2", 19, "1", "1", "3", "3", "5"),
    person("5901", "1", 2.0, "59", "2", 70, "1", "Z", "0", "5", "5", conj="4"),
    # H2: personne seule.
    person("5901", "2", 1.0, "59", "2", 80, "1", "Z", "0", "1", "1", conj="4"),
    # Hors ménage : doit être exclu.
    person("5901", "Z", 3.0, "59", "1", 85, "1", "Z", "0", "Z", "Z"),
    # H3, Arras : deux colocataires.
    person("6201", "1", 4.0, "62", "1", 25, "1", "Z", "0", "1", "2"),
    person("6201", "1", 4.0, "62", "2", 24, "1", "Z", "0", "7", "2"),
]

CODEBOOK = """COD_VAR;LIB_VAR;COD_MOD;LIB_MOD;TYPE_VAR;LONG_VAR
CANTVILLE;Département, canton-ou-ville du lieu de résidence (pseudo-canton);5901;Lille (5901);CHAR;5
CANTVILLE;Département, canton-ou-ville du lieu de résidence (pseudo-canton);6201;Arras (6201);CHAR;5
DEPT;Département du lieu de résidence;59;Nord (59);CHAR;3
DEPT;Département du lieu de résidence;62;Pas-de-Calais (62);CHAR;3
REGION;Région du lieu de résidence;32;Hauts-de-France;CHAR;2
SEXE;Sexe;1;Hommes;CHAR;1
SEXE;Sexe;2;Femmes;CHAR;1
STAT_CONJ;Statut conjugal;1;Marié(e);CHAR;1
DIPL;Diplôme le plus élevé;13;CAP, BEP ou diplôme de niveau équivalent;CHAR;2
"""


@pytest.fixture
def census(tmp_path):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=HEADER, delimiter=";")
    writer.writeheader()
    writer.writerows(ROWS)
    zip_path = tmp_path / "RP_test.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("FD_INDCVI_TEST.csv", buf.getvalue())
    codebook = tmp_path / "varmod.csv"
    codebook.write_text(CODEBOOK, encoding="utf-8")
    return zip_path, codebook


def test_sampling_keeps_whole_households_and_excludes_non_ordinary(census):
    zip_path, _ = census
    sample = sample_households(10, seed=1, zip_path=zip_path)
    assert [len(h) for h in sample.households] == [5, 1, 2]
    assert sample.persons_in_scope == 8
    assert sample.weighted_population == pytest.approx(19.0)
    # Électeurs : Français de 18 ans ou plus (H1 : 3 x 2 ; H2 : 1 ; H3 : 2 x 4).
    assert sample.weighted_voters == pytest.approx(15.0)


def test_sampling_is_deterministic_and_filterable(census):
    zip_path, _ = census
    first = sample_households(2, seed=7, zip_path=zip_path)
    second = sample_households(2, seed=7, zip_path=zip_path)
    key = [(h[0]["CANTVILLE"], h[0]["NUMMI"]) for h in first.households]
    assert key == [(h[0]["CANTVILLE"], h[0]["NUMMI"]) for h in second.households]
    only_62 = sample_households(5, seed=7, zip_path=zip_path, departements=frozenset({"62"}))
    assert [h[0]["DEPT"] for h in only_62.households] == ["62"]
    with pytest.raises(ValueError):
        sample_households(0, seed=1, zip_path=zip_path)


def test_family_links_and_voter_flags(census):
    zip_path, codebook = census
    sample = sample_households(10, seed=1, zip_path=zip_path)
    var_labels, modalities = load_codebook(codebook)
    citizens = {c.citizen_id: c for c in build_citizens(sample.households, modalities, var_labels)}
    ref, spouse, son, daughter, grandma = (citizens[f"M00001-0{i}"] for i in range(1, 6))
    labels = {link.cible: link.libelle for link in ref.liens_familiaux}
    assert labels == {
        spouse.citizen_id: "conjointe",
        son.citizen_id: "fils",
        daughter.citizen_id: "fille",
        grandma.citizen_id: "mère",
    }
    assert {link.libelle for link in daughter.liens_familiaux} >= {"frère", "grand-mère", "père"}
    assert any(link.libelle == "belle-mère" for link in spouse.liens_familiaux)
    assert [c.electeur for c in (ref, spouse, son, daughter, grandma)] == [
        True, False, False, True, True,
    ]  # fmt: skip
    flatmates = [citizens["M00003-01"], citizens["M00003-02"]]
    assert all(link.relation == "colocataire" for c in flatmates for link in c.liens_familiaux)
    assert "religion" in ref.a_apparier


def test_rendering_and_marginals(census):
    zip_path, codebook = census
    sample = sample_households(10, seed=1, zip_path=zip_path)
    var_labels, modalities = load_codebook(codebook)
    citizens = build_citizens(sample.households, modalities, var_labels)
    by_id = {c.citizen_id: c for c in citizens}
    ref = by_id["M00001-01"]
    recit = render_recit(ref, by_id)
    assert recit.startswith("J'ai 40 ans et je suis un homme.")
    assert "J'habite dans le secteur de Lille (Nord, Hauts-de-France)." in recit
    assert "Je suis marié." in recit and "J'ai un emploi." in recit
    spouse_recit = render_recit(by_id["M00001-02"], by_id)
    assert (
        "Je suis mariée." in spouse_recit
        and "Je n'ai pas la nationalité française." in spouse_recit
    )
    assert "conjointe (38 ans, non électrice)" in recit
    fiche = render_fiche(ref, by_id)
    assert "Profil M00001-01 — 40 ans" in fiche and "Lille" in fiche
    report = compare_marginals(citizens, sample)
    assert set(report) >= {"SEXE", "AGEREVQ", "REGION"}
    assert all(0.0 <= v["ensemble"] <= 1.0 for v in report.values())
