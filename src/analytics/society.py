"""Analyse du pilote « société » : ce que les liens du foyer changent au vote.

Fonctions pures sur un débat terminé et son réseau. Quatre mesures :

- ``pair_concordance`` : part des paires qui votent pareil, dans un foyer et entre inconnus ;
- ``rallying``         : quand deux personnes ne votaient pas pareil au départ, part de
  celles qui finissent sur le vote initial de l'autre, selon le lien ;
- ``influence_weights``: régression du score final sur son propre score initial, celui du
  foyer et celui des inconnus lus (forme de Friedkin-Johnsen) ;
- ``attention``        : part des réactions adressées au foyer, comparée à sa part parmi
  les personnes lues.

Dans le réseau ``inconnus``, personne ne lit son foyer : les mêmes mesures y donnent le
niveau attendu sans échange (conditions de vie partagées, mouvement d'ensemble du groupe).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from itertools import combinations

import numpy as np

from src.models.agent_response import AgentResponse, Vote
from src.models.debate import DebateState

__all__ = [
    "attention",
    "by_round",
    "influence_weights",
    "pair_concordance",
    "rallying",
    "signed_score",
    "summarize_condition",
]


def signed_score(response: AgentResponse) -> float:
    """Score de -1 (contre, conviction 10) à +1 (pour, conviction 10) ; abstention = 0."""
    sign = {Vote.POUR: 1, Vote.CONTRE: -1, Vote.ABSTENTION: 0}[response.vote]
    return sign * response.conviction_score / 10


def _by_agent(state: DebateState, round_index: int) -> dict[int, AgentResponse]:
    return {r.agent_id: r for r in state.rounds[round_index].responses}


def _same_vote(votes: Mapping[int, AgentResponse], pairs) -> dict:
    seen = [(a, b) for a, b in pairs if a in votes and b in votes]
    same = sum(votes[a].vote == votes[b].vote for a, b in seen)
    return {"paires": len(seen), "meme_vote": round(same / len(seen), 3) if seen else None}


def pair_concordance(state: DebateState, household_of: Mapping[int, str]) -> dict:
    """Part des paires qui votent pareil, au tour 0 et au dernier tour."""
    agents = sorted(household_of)
    inside = [(a, b) for a, b in combinations(agents, 2) if household_of[a] == household_of[b]]
    outside = [(a, b) for a, b in combinations(agents, 2) if household_of[a] != household_of[b]]
    first, last = _by_agent(state, 0), _by_agent(state, -1)
    return {
        "foyer": {"tour0": _same_vote(first, inside), "final": _same_vote(last, inside)},
        "inconnus": {"tour0": _same_vote(first, outside), "final": _same_vote(last, outside)},
    }


def rallying(state: DebateState, links: Mapping[str, Sequence[tuple[int, int]]]) -> dict:
    """Par type de lien : parmi les paires (lecteur, autre) en désaccord au tour 0, part des
    lecteurs dont le vote final est le vote initial de l'autre."""
    first, last = _by_agent(state, 0), _by_agent(state, -1)
    out = {}
    for kind, pairs in links.items():
        apart = [
            (a, b)
            for a, b in pairs
            if a in first and b in first and a in last and first[a].vote != first[b].vote
        ]
        joined = sum(last[a].vote == first[b].vote for a, b in apart)
        out[kind] = {
            "desaccords": len(apart),
            "rallies": joined,
            "taux": round(joined / len(apart), 3) if apart else None,
        }
    return out


def _ols(x: np.ndarray, y: np.ndarray) -> np.ndarray | None:
    if len(y) <= x.shape[1] or np.linalg.matrix_rank(x) < x.shape[1]:
        return None
    return np.linalg.lstsq(x, y, rcond=None)[0]


def influence_weights(
    state: DebateState,
    household_of: Mapping[int, str],
    mates_of: Mapping[int, Sequence[int]],
    strangers_of: Mapping[int, Sequence[int]],
    *,
    n_boot: int = 1000,
    seed: int = 0,
) -> dict | None:
    """score final = a + soi x score initial + foyer x moyenne du foyer + inconnus x moyenne
    des inconnus lus (scores initiaux). Intervalle à 95 % par rééchantillonnage des foyers.

    ``None`` si la régression n'est pas estimable (votes unanimes, trop peu de réponses).
    """
    first, last = _by_agent(state, 0), _by_agent(state, -1)
    rows, clusters = [], []
    for a in sorted(household_of):
        mates = [signed_score(first[b]) for b in mates_of.get(a, ()) if b in first]
        others = [signed_score(first[b]) for b in strangers_of.get(a, ()) if b in first]
        if a not in first or a not in last or not mates or not others:
            continue
        rows.append([
            1.0, signed_score(first[a]), float(np.mean(mates)), float(np.mean(others)),
            signed_score(last[a]),
        ])  # fmt: skip
        clusters.append(household_of[a])
    if not rows:
        return None
    data = np.array(rows)
    coef = _ols(data[:, :4], data[:, 4])
    if coef is None:
        return None
    names = ("soi", "foyer", "inconnus")
    rng = np.random.default_rng(seed)
    by_cluster: dict[str, list[int]] = {}
    for i, h in enumerate(clusters):
        by_cluster.setdefault(h, []).append(i)
    groups = list(by_cluster.values())
    draws = []
    for _ in range(n_boot):
        idx = np.concatenate([groups[g] for g in rng.integers(len(groups), size=len(groups))])
        est = _ols(data[idx, :4], data[idx, 4])
        if est is not None:
            draws.append(est[1:])
    interval = (
        np.percentile(np.array(draws), [2.5, 97.5], axis=0) if len(draws) >= n_boot // 2 else None
    )
    return {
        "reponses": len(rows),
        "foyers": len(groups),
        "poids": {n: round(float(coef[i + 1]), 3) for i, n in enumerate(names)},
        "ic95": {
            n: [round(float(interval[0][i]), 3), round(float(interval[1][i]), 3)]
            for i, n in enumerate(names)
        }
        if interval is not None
        else None,
    }


def attention(
    state: DebateState,
    mates_of: Mapping[int, Sequence[int]],
    neighbors: Mapping[int, set[int]],
) -> dict:
    """Réactions (``target_agents``) adressées au foyer, et part attendue si tous les lus
    recevaient la même attention."""
    to_mates = total = 0
    expected = 0.0
    for rs in state.rounds[1:]:
        for r in rs.responses:
            read = neighbors.get(r.agent_id, set()) - {r.agent_id}
            targets = [t for t in r.target_agents if t in read]
            mates = set(mates_of.get(r.agent_id, ())) & read
            if not targets or not read:
                continue
            total += len(targets)
            to_mates += sum(t in mates for t in targets)
            expected += len(targets) * len(mates) / len(read)
    return {
        "reactions": total,
        "vers_le_foyer": round(to_mates / total, 3) if total else None,
        "attendu": round(expected / total, 3) if total else None,
    }


def _tally(votes: Mapping[int, AgentResponse]) -> dict:
    counts = Counter(r.vote.value for r in votes.values())
    cast = counts["pour"] + counts["contre"]
    return {
        "pour": counts["pour"],
        "contre": counts["contre"],
        "abstention": counts["abstention"],
        "reponses": len(votes),
        "part_pour_exprimes": round(counts["pour"] / cast, 3) if cast else None,
    }


def summarize_condition(
    state: DebateState,
    household_of: Mapping[int, str],
    neighbors: Mapping[int, set[int]],
    *,
    seed: int = 0,
    last_round: int | None = None,
) -> dict:
    """Toutes les mesures pour un débat et son réseau de lecture.

    ``last_round`` : arrêter le débat à ce tour (mesures au fil des tours).
    """
    if last_round is not None:
        state = state.model_copy(update={"rounds": state.rounds[: last_round + 1]})
    agents = sorted(household_of)
    mates_of = {
        a: [b for b in agents if b != a and household_of[b] == household_of[a]] for a in agents
    }
    strangers_of = {
        a: sorted(b for b in neighbors.get(a, set()) if household_of[b] != household_of[a])
        for a in agents
    }
    read_mates = {a: [b for b in mates_of[a] if b in neighbors.get(a, set())] for a in agents}
    first, last = _by_agent(state, 0), _by_agent(state, -1)
    both = [a for a in agents if a in first and a in last]
    return {
        "votes_tour0": _tally(first),
        "votes_finaux": _tally(last),
        "changements_de_vote": sum(first[a].vote != last[a].vote for a in both),
        "comparables": len(both),
        "foyer_lu": any(read_mates.values()),
        "concordance": pair_concordance(state, household_of),
        "ralliement": rallying(
            state,
            {
                "foyer": [(a, b) for a in agents for b in mates_of[a]],
                "inconnus_lus": [(a, b) for a in agents for b in strangers_of[a]],
            },
        ),
        "poids": influence_weights(state, household_of, mates_of, strangers_of, seed=seed),
        "attention": attention(state, read_mates, neighbors),
    }


def by_round(
    state: DebateState,
    household_of: Mapping[int, str],
    neighbors: Mapping[int, set[int]],
    *,
    seed: int = 0,
) -> dict[str, dict]:
    """Les mêmes mesures après chaque tour d'échange : {numéro du tour: mesures}."""
    return {
        str(t): summarize_condition(state, household_of, neighbors, seed=seed, last_round=t)
        for t in range(1, len(state.rounds))
    }
