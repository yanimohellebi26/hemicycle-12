"""Réseau social des citoyens : personnes du même foyer (recensement) et inconnus.

Trois réseaux sur les mêmes citoyens, pour séparer ce que la famille ajoute (questions 18
et 19 de QUESTIONS_DE_RECHERCHE.md) :

- ``inconnus``      : chacun lit ``k`` inconnus ; jamais une personne de son foyer ;
- ``foyer_anonyme`` : les personnes du foyer remplacent autant d'inconnus, sans être
  signalées (même exposition que ``foyer``, lien invisible) ;
- ``foyer``         : même réseau, et le lien est écrit (« ta conjointe », « ton fils »).
- ``semblables``    : ``k`` inconnus, les plus semblables d'abord (logement, âge, diplôme,
  activité) ; jamais une personne du foyer. Isole la ressemblance de la parenté (homophilie).

Les inconnus sont tirés dans le même ordre dans les trois réseaux : passer de ``inconnus``
à ``foyer`` remplace seulement les derniers inconnus par les personnes du foyer.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

from src.population.profiles import Citizen, profile_groups

MODES = ("inconnus", "foyer_anonyme", "foyer", "semblables")
# Réseaux joués par défaut ; ``semblables`` se demande explicitement.
DEFAULT_MODES = ("inconnus", "foyer_anonyme", "foyer")
SIMILARITY_KEYS = ("statut_logement", "tranche_age", "diplome", "activite")

_FEMININ = {
    "conjointe", "mère", "fille", "sœur", "grand-mère", "petite-fille", "belle-mère",
    "belle-fille",
}  # fmt: skip


def select_households(
    citizens: Sequence[Citizen], k: int, seed: int, *, min_voters: int = 2
) -> list[Citizen]:
    """``k`` électeurs pris par foyers entiers (au moins ``min_voters`` électeurs par foyer).

    Les foyers sont tirés au hasard ; un foyer qui ferait dépasser ``k`` est sauté. L'ordre
    final est mélangé : deux personnes d'un même foyer n'ont pas des numéros voisins.
    """
    rng = random.Random(f"foyers:{seed}")
    households: dict[str, list[Citizen]] = {}
    for c in citizens:
        if c.electeur:
            households.setdefault(c.menage_id, []).append(c)
    order = sorted(h for h, members in households.items() if len(members) >= min_voters)
    rng.shuffle(order)
    picked: list[str] = []
    total = 0
    for h in order:
        if total + len(households[h]) <= k:
            picked.append(h)
            total += len(households[h])
        if total == k:
            break
    if total < k:
        # Il manque moins qu'un foyer : on échange un foyer retenu contre un plus grand.
        left = [h for h in order if h not in set(picked)]
        swap = next(
            ((a, b) for a in picked for b in left
             if len(households[b]) - len(households[a]) == k - total),
            None,
        )  # fmt: skip
        if swap is None:
            raise ValueError(f"seulement {total} électeurs dans des foyers de {min_voters}+")
        picked[picked.index(swap[0])] = swap[1]
    chosen = [c for h in picked for c in households[h]]
    rng.shuffle(chosen)
    return chosen


def link_label(viewer: Citizen, other: Citizen) -> str:
    """Comment ``viewer`` désigne ``other``, qui vit avec lui : « ta conjointe », « ton fils »."""
    female = other.codes.get("SEXE") == "2"
    libelle = next((x.libelle for x in viewer.liens_familiaux if x.cible == other.citizen_id), None)
    if libelle is None:
        return "une personne de ton foyer"
    if libelle == "autre membre de la famille":
        return "un autre membre de ta famille"
    if libelle == "colocataire":
        return "ta colocataire" if female else "ton colocataire"
    return f"{'ta' if libelle in _FEMININ else 'ton'} {libelle}"


def link_relation(viewer: Citizen, other: Citizen) -> str:
    """Clé neutre du lien (conjoint, parent, enfant...), ou ``foyer`` s'il n'est pas décrit."""
    return next(
        (x.relation for x in viewer.liens_familiaux if x.cible == other.citizen_id), "foyer"
    )


def social_network(
    citizens: Sequence[Citizen], k: int, seed: int, mode: str
) -> tuple[dict[int, set[int]], dict[int, dict[int, str]]]:
    """Réseau de lecture : agent -> agents dont il lit l'avis, et agent -> {proche: libellé}.

    ``citizens[i]`` est l'agent ``i + 1``. Chacun lit ``k`` autres personnes au plus. Les
    libellés ne sont remplis que dans le mode ``foyer``.
    """
    if mode not in MODES:
        raise ValueError(f"réseau inconnu : {mode} (disponibles : {', '.join(MODES)})")
    by_household: dict[str, list[int]] = {}
    for i, c in enumerate(citizens, start=1):
        by_household.setdefault(c.menage_id, []).append(i)
    neighbors: dict[int, set[int]] = {}
    labels: dict[int, dict[int, str]] = {}
    groups = [profile_groups(c) for c in citizens]
    for i, c in enumerate(citizens, start=1):
        mates = [j for j in by_household[c.menage_id] if j != i]
        strangers = [j for j in range(1, len(citizens) + 1) if j not in by_household[c.menage_id]]
        random.Random(f"reseau:{seed}:{c.citizen_id}").shuffle(strangers)
        if mode == "inconnus":
            neighbors[i] = set(strangers[:k])
            continue
        if mode == "semblables":
            # Tri stable : à ressemblance égale, l'ordre au hasard des inconnus départage.
            def shared(j: int, g: dict = groups[i - 1]) -> int:
                return sum(groups[j - 1][key] == g[key] for key in SIMILARITY_KEYS)

            neighbors[i] = set(sorted(strangers, key=shared, reverse=True)[:k])
            continue
        mates = mates[:k]
        neighbors[i] = set(mates) | set(strangers[: k - len(mates)])
        if mode == "foyer":
            labels[i] = {j: link_label(c, citizens[j - 1]) for j in mates}
    return neighbors, labels


def household_pairs(citizens: Sequence[Citizen]) -> list[tuple[int, int, str]]:
    """Paires d'agents d'un même foyer : (agent, agent, lien vu par le premier)."""
    pairs = []
    for i, a in enumerate(citizens, start=1):
        for j, b in enumerate(citizens, start=1):
            if i < j and a.menage_id == b.menage_id:
                pairs.append((i, j, link_relation(a, b)))
    return pairs
