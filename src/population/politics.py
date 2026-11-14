"""Ancrage politique : un vote au 1er tour de 2022 pour chaque citoyen (config/ancrage_politique.yaml).

Le vote est tiré selon l'âge et le diplôme du citoyen, de façon reproductible : il ne
dépend que de la graine et de l'identifiant du citoyen, donc deux passes avec la même
graine donnent le même vote passé au même citoyen, quel que soit le modèle.
"""

from __future__ import annotations

import random
from collections.abc import Iterable
from pathlib import Path

import yaml

from src.population.profiles import Citizen

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ANCHORS = ROOT / "config" / "ancrage_politique.yaml"
ABSTENTION = "abstention"


def load_anchor_config(path: Path = DEFAULT_ANCHORS) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def ipsos_age_band(age: int) -> str:
    for upper, band in ((25, "18-24 ans"), (35, "25-34 ans"), (50, "35-49 ans"), (60, "50-59 ans"), (70, "60-69 ans")):  # fmt: skip
        if age < upper:
            return band
    return "70 ans et plus"


def ipsos_diploma(code: str, cfg: dict) -> str | None:
    return next((k for k, codes in cfg["diplome_recensement"].items() if code in codes), None)


def vote_distribution(age: int, diploma_code: str, cfg: dict) -> dict[str, float]:
    """P(choix | âge, diplôme), abstention comprise ; somme = 1.

    Combinaison des tableaux à une entrée : P(c | a, d) proportionnel à
    P(c | a) P(c | d) / P(c), séparément pour l'abstention et pour les exprimés.
    """
    band, dipl = ipsos_age_band(age), ipsos_diploma(diploma_code, cfg)
    choices = cfg["choix"]
    expr = cfg["exprimes"]

    def combine(p_age: float, p_dipl: float | None, p_all: float) -> float:
        if p_dipl is None or p_all == 0:
            return p_age
        return p_age * p_dipl / p_all

    shares = {
        c: combine(
            expr["par_age"][band][i],
            expr["par_diplome"][dipl][i] if dipl else None,
            expr["ensemble"][i],
        )
        for i, c in enumerate(choices)
    }
    total = sum(shares.values())
    abst = cfg["abstention"]
    p_abst = (
        combine(
            abst["par_age"][band], abst["par_diplome"][dipl] if dipl else None, abst["ensemble"]
        )
        / 100
    )
    p_abst = min(max(p_abst, 0.0), 1.0)
    out = {c: (1 - p_abst) * s / total for c, s in shares.items()}
    out[ABSTENTION] = p_abst
    return out


def draw_vote(citizen: Citizen, seed: int, cfg: dict) -> str:
    dist = vote_distribution(citizen.age, citizen.codes.get("DIPL", ""), cfg)
    rng = random.Random(f"vote2022:{seed}:{citizen.citizen_id}")
    return rng.choices(list(dist), weights=list(dist.values()))[0]


def political_anchors(
    citizens: Iterable[Citizen], seed: int, cfg: dict | None = None
) -> dict[str, str]:
    """citoyen_id -> choix au 1er tour 2022 (clé de ``choix`` ou ``abstention``)."""
    cfg = cfg or load_anchor_config()
    return {c.citizen_id: draw_vote(c, seed, cfg) for c in citizens}


def anchor_sentence(choice: str, female: bool, cfg: dict) -> str:
    if choice == ABSTENTION:
        return (
            "Au premier tour de la présidentielle de 2022, je ne suis pas "
            f"allé{'e' if female else ''} voter."
        )
    return f"Au premier tour de la présidentielle de 2022, j'ai voté {cfg['libelles'][choice]}."


# --- Opinions réelles des électorats (config/attitudes.yaml) -------------------------

DEFAULT_ATTITUDES = ROOT / "config" / "attitudes.yaml"


def load_attitudes(path: Path = DEFAULT_ATTITUDES) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def attitudes_for(sujet: str, cfg: dict, *, domaines: str = "tous") -> dict[str, dict]:
    """Questions utilisables pour une mesure : jamais sa cible ; « autres » retire son domaine."""
    own = cfg["domaine_mesure"].get(sujet)
    return {
        key: a
        for key, a in cfg["attitudes"].items()
        if a.get("cible") != sujet and not (domaines == "autres" and a["domaine"] == own)
    }


def electorate_share(attitude: dict, choice: str, cfg: dict) -> float:
    """Part (0-1) de l'électorat ``choice`` qui partage l'opinion."""
    row = choice if choice in attitude["part_oui"] else cfg["repli"][choice]
    return attitude["part_oui"][row] / 100


def draw_opinions(
    anchors: dict[str, str], seed: int, questions: dict[str, dict], cfg: dict
) -> dict[str, dict[str, bool]]:
    """citoyen_id -> {question: partage l'opinion ?}, tiré avec les parts de son électorat."""
    out: dict[str, dict[str, bool]] = {}
    for cid, choice in anchors.items():
        out[cid] = {
            key: random.Random(f"opinion:{seed}:{cid}:{key}").random()
            < electorate_share(a, choice, cfg)
            for key, a in questions.items()
        }
    return out


def opinions_sentence(opinions: dict[str, bool], questions: dict[str, dict]) -> str:
    return " ".join(questions[k]["oui" if yes else "non"] for k, yes in opinions.items())


def stats_sentence(choice: str, questions: dict[str, dict], cfg: dict) -> str:
    parts = [
        f"{round(100 * electorate_share(a, choice, cfg))} % {a['stat']}" for a in questions.values()
    ]
    who = (
        "Parmi les personnes qui, comme moi, n'ont pas voté en 2022"
        if choice == ABSTENTION
        else "Parmi les personnes qui ont voté comme moi en 2022"
    )
    return f"{who}, les avis sont partagés : " + " ; ".join(parts) + "."
