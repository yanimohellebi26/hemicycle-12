"""Aggregate per-debate metrics from a DebateState (spec §8).

Combines the per-round scalar metrics (convergence, entropy, polarization,
vote tally) with the cumulative influence graph and per-agent flip rates into
one structured, serialisable result.
"""

from __future__ import annotations

from itertools import pairwise

from pydantic import BaseModel, ConfigDict

from src.analytics.influence import (
    build_influence_graph,
    detect_communities,
    influence_centrality,
    most_influential,
)
from src.analytics.metrics import (
    convergence_index,
    polarization_index,
    shannon_entropy,
    signed_score,
)
from src.models.agent_response import Vote
from src.models.debate import DebateState


class RoundMetrics(BaseModel):
    model_config = ConfigDict(frozen=True)

    round_num: int
    convergence_index: float | None
    shannon_entropy: float
    polarization: float
    votes: dict[str, int]
    mean_conviction: float
    # Share of the answers held by the larger of the two sides: 1.0 = consensus.
    # None in metrics stored before December 2026.
    consensus: float | None = None
    missing_responses: int = 0
    observed_responses: int = 0
    convergence_sample_size: int = 0


class DebateMetrics(BaseModel):
    model_config = ConfigDict(frozen=True)

    debate_id: str
    n_rounds: int
    converged: bool
    rounds: tuple[RoundMetrics, ...]
    flip_rate: dict[int, float | None]
    centrality: dict[int, dict[str, float]]
    communities: tuple[tuple[int, ...], ...]
    most_influential_agent: int | None


def flip_rate_by_agent(state: DebateState) -> dict[int, float | None]:
    """TF_i = vote changes across consecutive rounds / number of transitions."""
    if state.current_round < 2:
        return {r.agent_id: 0.0 for r in state.rounds[0].responses} if state.rounds else {}

    votes_by_agent: dict[int, list[tuple[int, Vote]]] = {}
    for rs in state.rounds:
        for r in rs.responses:
            votes_by_agent.setdefault(r.agent_id, []).append((rs.round_num, r.vote))

    result = {}
    for agent_id, votes in votes_by_agent.items():
        pairs = [(a[1], b[1]) for a, b in pairwise(votes) if b[0] == a[0] + 1]
        result[agent_id] = sum(a != b for a, b in pairs) / len(pairs) if pairs else None
    return result


def compute_metrics(state: DebateState) -> DebateMetrics:
    """Full metric bundle for one debate."""
    baseline = {r.agent_id: signed_score(r) for r in state.rounds[0].responses} if state.rounds else {}

    round_metrics: list[RoundMetrics] = []
    for rs in state.rounds:
        vt = rs.conviction_vector()
        tally = rs.vote_tally()
        current = {r.agent_id: signed_score(r) for r in rs.responses}
        matched = sorted(baseline.keys() & current.keys())
        round_metrics.append(
            RoundMetrics(
                round_num=rs.round_num,
                convergence_index=convergence_index(
                    [baseline[i] for i in matched], [current[i] for i in matched]
                ) if len(matched) >= 2 else None,
                shannon_entropy=shannon_entropy(vt),
                polarization=polarization_index(list(current.values())),
                votes={v.value: c for v, c in tally.items()},
                mean_conviction=(sum(vt) / len(vt)) if vt else 0.0,
                consensus=max(tally[Vote.POUR], tally[Vote.CONTRE]) / len(vt) if vt else None,
                missing_responses=len(rs.failures),
                observed_responses=len(rs.responses),
                convergence_sample_size=len(matched),
            )
        )

    all_responses = [r for rs in state.rounds for r in rs.responses]
    agent_ids = sorted({r.agent_id for r in all_responses})
    graph = build_influence_graph(all_responses, agent_ids)

    return DebateMetrics(
        debate_id=state.debate_id,
        n_rounds=state.current_round,
        converged=state.converged,
        rounds=tuple(round_metrics),
        flip_rate=flip_rate_by_agent(state),
        centrality=influence_centrality(graph),
        communities=tuple(tuple(sorted(c)) for c in detect_communities(graph)),
        most_influential_agent=most_influential(graph),
    )
