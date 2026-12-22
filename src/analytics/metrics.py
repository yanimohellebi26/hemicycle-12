"""Opinion-dynamics metrics (spec §8.2).

Convergence and polarization read the *signed opinion* of each agent: the vote gives
the side, the conviction gives the distance from neutral (-1 = against, 10/10;
0 = abstention; +1 = for, 10/10). Conviction alone cannot tell two camps apart: six
« pour » and six « contre » at 9/10 would look like a perfect agreement.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np

from src.models.agent_response import MAX_CONVICTION, AgentResponse, Vote

# Gap between the mean opinions of two camps that are both convinced at 9/10. From
# there on, the gap counts as full.
FULL_GAP = 1.8

_SIGN = {Vote.POUR: 1, Vote.CONTRE: -1, Vote.ABSTENTION: 0}


def signed_score(response: AgentResponse) -> float:
    """Opinion from -1 (contre, conviction 10) to +1 (pour, conviction 10); abstention = 0."""
    return _SIGN[response.vote] * response.conviction_score / MAX_CONVICTION


def convergence_index(v0: Sequence[float], vt: Sequence[float]) -> float | None:
    """IC(t) = 1 - Var(V(t)) / Var(V(0)), on signed opinions.

    0 => same spread as the start, 1 => everyone holds the same opinion, negative =>
    opinions moved further apart. ``None`` when the agents all started from the same
    opinion and then diverged: the ratio has no meaning.
    """
    var0, var_t = float(np.var(v0)), float(np.var(vt))
    if var_t == 0.0:
        return 1.0
    if var0 == 0.0:
        return None
    return 1.0 - var_t / var0


def polarization_index(opinions: Sequence[float]) -> float:
    """Split into two opposed camps, from 0 to 1, on signed opinions.

    ``4 x share for x share against x gap``: the first factor is 1 for two equal camps
    and falls with the smaller one (0.56 for 10 against 2, 0 for a single camp); the gap
    is the distance between the two mean opinions, full from 9/10 on each side
    (``FULL_GAP``). Abstentions belong to neither camp and lower both shares.
    """
    if not opinions:
        return 0.0
    pour = [x for x in opinions if x > 0]
    contre = [x for x in opinions if x < 0]
    if not pour or not contre:
        return 0.0
    balance = 4 * len(pour) * len(contre) / len(opinions) ** 2
    gap = float(np.mean(pour)) - float(np.mean(contre))
    # Rounded before the cap: 0.9 + 0.9 must reach 1.8 despite floating-point noise.
    return balance * min(1.0, round(gap / FULL_GAP, 12))


def shannon_entropy(convictions: Sequence[int], *, bins: int = 10) -> float:
    """H = -sum(p_k * log2(p_k)) over the conviction distribution (spec §8.2).

    Convictions are in [1, 10]; binned into `bins` buckets. Max = log2(bins). It measures
    how much agents differ in intensity, whatever their side.
    """
    if not convictions:
        return 0.0
    hist, _ = np.histogram(convictions, bins=bins, range=(1, 10))
    total = hist.sum()
    if total == 0:
        return 0.0
    probs = hist[hist > 0] / total
    return float(-np.sum(probs * np.log2(probs)))


def max_entropy(bins: int = 10) -> float:
    """Theoretical maximum entropy for the given bin count."""
    return math.log2(bins)
