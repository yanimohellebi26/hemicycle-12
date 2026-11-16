"""Analyse du pilote « exposition » : lire des articles déplace-t-il le vote ?

Les mêmes citoyens votent une fois par condition : sans article (témoin), après des articles
qui vont dans le sens de la mesure, contre elle, ou neutres. Chaque condition est comparée
au témoin, citoyen par citoyen. Fonctions pures sur des débats d'un seul tour.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Mapping, Sequence

import numpy as np

from src.analytics.society import signed_score
from src.models.agent_response import AgentResponse, Vote
from src.models.debate import DebateState

__all__ = ["clean_lead", "mentions", "shift", "summarize_condition", "tally"]

_TAIL = re.compile(
    r"\s*(\[…\]|\[\.\.\.\]|L[\u2019']article .* est apparu en premier sur .*|The post .*)$"
)


_BYLINE = re.compile(r"^Par [^,]{3,60}, le \w+ \d{1,2} \S+ \d{4} à \d{1,2}:\d{2}\s*")


def clean_lead(text: str, limit: int = 400) -> str:
    """Chapô sans la signature automatique du flux (« L'article ... est apparu en premier
    sur ... ») ni la ligne d'auteur placée en tête, coupé à ``limit`` caractères."""
    text = _BYLINE.sub("", " ".join(text.split()))
    while (cut := _TAIL.sub("", text)) != text:
        text = cut
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0] + "…"
    return text


def _votes(state: DebateState) -> dict[int, AgentResponse]:
    return {r.agent_id: r for r in state.rounds[-1].responses}


def tally(state: DebateState) -> dict:
    votes = _votes(state)
    counts = Counter(r.vote.value for r in votes.values())
    cast = counts["pour"] + counts["contre"]
    return {
        "pour": counts["pour"],
        "contre": counts["contre"],
        "abstention": counts["abstention"],
        "reponses": len(votes),
        "part_pour_exprimes": round(counts["pour"] / cast, 3) if cast else None,
        "score_moyen": round(float(np.mean([signed_score(r) for r in votes.values()])), 3)
        if votes else None,
        "conviction_moyenne": round(float(np.mean([r.conviction_score for r in votes.values()])), 2)
        if votes else None,
    }  # fmt: skip


def shift(
    treated: DebateState,
    control: DebateState,
    household_of: Mapping[int, str],
    *,
    n_boot: int = 2000,
    seed: int = 0,
) -> dict:
    """Condition moins témoin, sur les mêmes citoyens : changements de vote et écart du
    score signé (de -1, contre et sûr de soi, à +1, pour et sûr de soi). Intervalle à 95 %
    par rééchantillonnage des foyers ; il ne couvre pas l'aléa d'un tirage à l'autre."""
    t, c = _votes(treated), _votes(control)
    both = sorted(set(t) & set(c))
    if not both:
        return {"comparables": 0}
    moved = Counter(t[a].vote.value for a in both if t[a].vote != c[a].vote)
    diffs = np.array([signed_score(t[a]) - signed_score(c[a]) for a in both])
    by_household: dict[str, list[int]] = {}
    for i, a in enumerate(both):
        by_household.setdefault(household_of[a], []).append(i)
    groups = list(by_household.values())
    rng = np.random.default_rng(seed)
    draws = [
        diffs[np.concatenate([groups[g] for g in rng.integers(len(groups), size=len(groups))])]
        .mean()
        for _ in range(n_boot)
    ]
    low, high = np.percentile(draws, [2.5, 97.5])
    pour = lambda votes: sum(votes[a].vote == Vote.POUR for a in both) / len(both)  # noqa: E731
    return {
        "comparables": len(both),
        "changements": sum(moved.values()),
        **{f"vers_{v.value}": moved[v.value] for v in Vote},
        "ecart_pour": round(pour(t) - pour(c), 3),
        "ecart_score": round(float(diffs.mean()), 3),
        "ic95": [round(float(low), 3), round(float(high), 3)],
    }


def mentions(state: DebateState, names: Sequence[str]) -> float | None:
    """Part des réponses qui nomment au moins un des médias lus."""
    votes = _votes(state)
    if not votes or not names:
        return None
    pattern = re.compile("|".join(re.escape(n) for n in names), re.IGNORECASE)
    hits = sum(
        bool(pattern.search(" ".join([r.position, *r.arguments]))) for r in votes.values()
    )
    return round(hits / len(votes), 3)


def summarize_condition(
    state: DebateState,
    control: DebateState | None,
    reference: DebateState | None,
    household_of: Mapping[int, str],
    media_names: Sequence[str] = (),
    *,
    seed: int = 0,
) -> dict:
    """Votes d'une condition, écart au témoin de la passe, écart à un tour 0 plus ancien
    (``reference`` : pour le témoin, c'est l'aléa entre deux tirages identiques)."""
    return {
        "votes": tally(state),
        "vs_temoin": shift(state, control, household_of, seed=seed) if control else None,
        "vs_reference": shift(state, reference, household_of, seed=seed) if reference else None,
        "cite_un_media": mentions(state, media_names),
    }
