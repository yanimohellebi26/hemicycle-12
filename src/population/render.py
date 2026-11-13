"""Mise en texte d'un profil de citoyen pour le prompt d'un agent, sans LLM.

Deux formes, pour pouvoir comparer leur effet (question 16) :
- ``fiche`` : liste structurée des attributs ;
- ``recit`` : courte présentation à la première personne, construite par gabarits.

Le texte est produit par des gabarits fixes et non par un modèle de langage : un LLM qui
rédigerait les biographies y injecterait ses propres stéréotypes.
"""

from __future__ import annotations

import re

from src.population.profiles import Citizen

# Code géographique en fin de libellé : "(0101)", "(59)", "(2A)" ; pas "Marié(e)".
_CODE_SUFFIX = re.compile(r"\s*\(\d[0-9A-Z]*\)\s*$")

# Formes genrées (masculin, féminin) pour le récit à la première personne.
_CONJ = {
    "1": ("marié", "mariée"),
    "2": ("pacsé", "pacsée"),
    "3": ("en concubinage ou en union libre", "en concubinage ou en union libre"),
    "4": ("veuf", "veuve"),
    "5": ("divorcé", "divorcée"),
    "6": ("célibataire", "célibataire"),
}
_ACTIVITY = {
    "11": ("J'ai un emploi", "J'ai un emploi"),
    "12": ("Je suis au chômage", "Je suis au chômage"),
    "21": ("Je suis retraité", "Je suis retraitée"),
    "22": ("Je suis élève ou étudiant", "Je suis élève ou étudiante"),
    "24": ("Je suis homme au foyer", "Je suis femme au foyer"),
    "25": ("Je n'ai pas d'activité professionnelle", "Je n'ai pas d'activité professionnelle"),
}
_GROUP = {
    "1": ("agriculteur exploitant", "agricultrice exploitante"),
    "2": (
        "artisan, commerçant ou chef d'entreprise",
        "artisane, commerçante ou cheffe d'entreprise",
    ),
    "3": ("cadre", "cadre"),
    "4": ("profession intermédiaire", "profession intermédiaire"),
    "5": ("employé", "employée"),
    "6": ("ouvrier", "ouvrière"),
}
_SEXE = {"1": "Homme", "2": "Femme"}


def _clean(value: str) -> str:
    """'Ambérieu-en-Bugey (0101)' -> 'Ambérieu-en-Bugey'."""
    return _CODE_SUFFIX.sub("", value).strip()


def _de(place: str) -> str:
    """Préposition 'de' contractée : du Pilat, des Sables, de la Roche, d'Attignat."""
    for article, contracted in (("Le ", "du "), ("Les ", "des "), ("La ", "de la ")):
        if place.startswith(article):
            return contracted + place[len(article) :]
    if place.startswith(("L'", "L\u2019")):
        return "de l'" + place[2:]
    return ("d'" if place[:1].upper() in "AEIOUYÉÈÊÀÂÎÔÛ" else "de ") + place


def _relatives(citizen: Citizen, population: dict[str, Citizen]) -> list[str]:
    parts = []
    for link in citizen.liens_familiaux:
        other = population.get(link.cible)
        if other is None:
            parts.append(link.libelle)
            continue
        noun = "électrice" if other.codes.get("SEXE") == "2" else "électeur"
        status = noun if other.electeur else f"non {noun}"
        parts.append(f"{link.libelle} ({other.age} ans, {status})")
    return parts


def render_fiche(citizen: Citizen, population: dict[str, Citizen] | None = None) -> str:
    lines = [f"Profil {citizen.citizen_id} — {citizen.age} ans"]
    for rubrique, values in citizen.attributs.items():
        if not values:
            continue
        lines.append(f"[{rubrique.replace('_', ' ')}]")
        for label, value in values.items():
            if label == "Sexe":
                value = _SEXE.get(citizen.codes.get("SEXE", ""), value)
            lines.append(f"- {label} : {_clean(value)}")
    family = _relatives(citizen, population or {})
    if family:
        lines.append("[liens familiaux dans le logement]")
        lines.extend(f"- {item}" for item in family)
    return "\n".join(lines)


def render_recit(citizen: Citizen, population: dict[str, Citizen] | None = None) -> str:
    c = citizen.codes
    a = {k: v for values in citizen.attributs.values() for k, v in values.items()}

    def get(label_start: str) -> str | None:
        for label, value in a.items():
            if label.startswith(label_start):
                return _clean(value)
        return None

    female = c.get("SEXE") == "2"
    g = 1 if female else 0
    sentences = [f"J'ai {citizen.age} ans et je suis {'une femme' if female else 'un homme'}."]
    # CANTVILLE est un pseudo-canton : une grande ville ou un groupe de communes.
    place = get("Département, canton-ou-ville")
    dept = get("Département du lieu de résidence")
    region = get("Région")
    if place:
        where = ", ".join(x for x in (dept, region) if x)
        sentences.append(f"J'habite dans le secteur {_de(place)}{f' ({where})' if where else ''}.")
    if c.get("STAT_CONJ") in _CONJ:
        sentences.append(f"Je suis {_CONJ[c['STAT_CONJ']][g]}.")
    family = _relatives(citizen, population or {})
    if family:
        sentences.append("Je vis avec : " + ", ".join(family) + ".")
    elif c.get("INPER") == "1":
        sentences.append("Je vis seul." if not female else "Je vis seule.")
    diploma = get("Diplôme")
    if diploma:
        sentences.append(f"Diplôme le plus élevé : {diploma}.")
    sector = get("Activité économique")
    if c.get("TACT") in _ACTIVITY:
        phrase = _ACTIVITY[c["TACT"]][g]
        if c["TACT"] == "11" and c.get("GS") in _GROUP:
            phrase += f", comme {_GROUP[c['GS']][g]}"
        if c["TACT"] == "11" and c.get("TP") == "2":
            phrase += ", à temps partiel"
        sentences.append(phrase + ".")
    if sector:
        sentences.append(f"Secteur : {sector}.")
    housing = get("Statut d'occupation")
    lodging = get("Type de logement")
    cars = get("Nombre de voitures")
    if housing or lodging:
        sentences.append(
            "Logement : " + ", ".join(x.lower() for x in (lodging, housing) if x) + "."
        )
    if cars:
        sentences.append(f"Voitures du ménage : {cars.lower()}.")
    if c.get("IMMI") == "1":
        sentences.append("Je suis né à l'étranger." if not female else "Je suis née à l'étranger.")
    if c.get("INATC") == "2":
        sentences.append("Je n'ai pas la nationalité française.")
    return " ".join(sentences)
