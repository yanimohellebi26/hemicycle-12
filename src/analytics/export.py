"""Export debate results to JSON and CSV (spec §9 — experimental data).

Pure, side-effect-free serialisers used by both the API export endpoints and the
batch experiment runner. Three flat tabular shapes are offered, each a list of
plain dicts ready for ``csv.DictWriter``:

* ``metrics_round_rows`` — one row per round (the metric time-series, §8).
* ``response_rows``      — one row per agent per round (raw votes/positions).
* ``summary_row``        — one row per debate run (the §9 aggregate unit).
"""

from __future__ import annotations

import csv
import io
import json

from src.analytics.summary import DebateMetrics, compute_metrics
from src.models.debate import DebateState

ROUND_FIELDS = (
    "debate_id",
    "round_num",
    "convergence_index",
    "shannon_entropy",
    "polarization",
    "mean_conviction",
    "consensus",
    "votes_pour",
    "votes_contre",
    "votes_abstention",
    "missing_responses",
    "observed_responses",
    "convergence_sample_size",
)

RESPONSE_FIELDS = (
    "debate_id",
    "round_num",
    "agent_id",
    "vote",
    "conviction_score",
    "position_changed",
    "n_targets",
    "n_citations",
    "position",
    "served_model",
    "served_host",
    "used_fallback",
    "status",
    "failure_reason",
)

SUMMARY_FIELDS = (
    "debate_id",
    "topic_id",
    "configuration",
    "n_rounds",
    "converged",
    "final_convergence_index",
    "final_polarization",
    "final_entropy",
    "most_influential_agent",
    "n_communities",
)


def _resolve(state: DebateState, metrics: DebateMetrics | None) -> DebateMetrics:
    return metrics if metrics is not None else compute_metrics(state)


def metrics_round_rows(metrics: DebateMetrics) -> list[dict]:
    """One flat row per round — the metric time-series."""
    return [
        {
            "debate_id": metrics.debate_id,
            "round_num": r.round_num,
            "convergence_index": round(r.convergence_index, 6) if r.convergence_index is not None else None,
            "shannon_entropy": round(r.shannon_entropy, 6),
            "polarization": round(r.polarization, 6),
            "mean_conviction": round(r.mean_conviction, 6),
            "consensus": round(r.consensus, 6) if r.consensus is not None else None,
            "votes_pour": r.votes.get("pour", 0),
            "votes_contre": r.votes.get("contre", 0),
            "votes_abstention": r.votes.get("abstention", 0),
            "missing_responses": r.missing_responses,
            "observed_responses": r.observed_responses,
            "convergence_sample_size": r.convergence_sample_size,
        }
        for r in metrics.rounds
    ]


def response_rows(state: DebateState) -> list[dict]:
    """One flat row per agent per round — the raw debate record."""
    return [
        {
            "debate_id": state.debate_id,
            "round_num": rs.round_num,
            "agent_id": resp.agent_id,
            "vote": resp.vote.value,
            "conviction_score": resp.conviction_score,
            "position_changed": resp.position_changed,
            "n_targets": len(resp.target_agents),
            "n_citations": len(resp.rag_citations),
            "position": resp.position,
            "served_model": resp.served.model if resp.served else None,
            "served_host": resp.served.host if resp.served else None,
            "used_fallback": resp.served.used_fallback if resp.served else None,
            "status": "observed",
            "failure_reason": "",
        }
        for rs in state.rounds
        for resp in rs.responses
    ] + [
        {
            "debate_id": state.debate_id,
            "round_num": rs.round_num,
            "agent_id": failure.agent_id,
            "status": "missing",
            "failure_reason": failure.reason,
            "vote": None,
            "conviction_score": None,
        }
        for rs in state.rounds for failure in rs.failures
    ]


def summary_row(state: DebateState, metrics: DebateMetrics | None = None) -> dict:
    """One flat row summarising a whole debate run (the §9 aggregate unit)."""
    metrics = _resolve(state, metrics)
    last = metrics.rounds[-1] if metrics.rounds else None
    return {
        "debate_id": metrics.debate_id,
        "topic_id": state.config.topic_id,
        "configuration": state.config.configuration.value,
        "n_rounds": metrics.n_rounds,
        "converged": metrics.converged,
        "final_convergence_index": round(last.convergence_index, 6) if last and last.convergence_index is not None else None,
        "final_polarization": round(last.polarization, 6) if last else 0.0,
        "final_entropy": round(last.shannon_entropy, 6) if last else 0.0,
        "most_influential_agent": metrics.most_influential_agent,
        "n_communities": len(metrics.communities),
    }


def rows_to_csv(rows: list[dict], fieldnames: tuple[str, ...]) -> str:
    """Render rows as a CSV string. Unknown keys are ignored, missing ones blank."""
    buffer = io.StringIO()
    writer = csv.DictWriter(
        buffer, fieldnames=list(fieldnames), extrasaction="ignore", lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def debate_to_dict(state: DebateState, metrics: DebateMetrics | None = None) -> dict:
    """Full debate as a JSON-ready dict: immutable state + computed metrics."""
    metrics = _resolve(state, metrics)
    return {
        "state": state.model_dump(mode="json"),
        "metrics": metrics.model_dump(mode="json"),
    }


def debate_to_json(
    state: DebateState, metrics: DebateMetrics | None = None, *, indent: int | None = 2
) -> str:
    """Full debate serialised to a JSON string (UTF-8, non-ASCII preserved)."""
    return json.dumps(debate_to_dict(state, metrics), ensure_ascii=False, indent=indent)


def debate_to_csv(state: DebateState, *, kind: str = "rounds") -> str:
    """Debate as CSV. ``kind='rounds'`` for the metric series, ``'responses'`` for raw."""
    if kind == "rounds":
        return rows_to_csv(metrics_round_rows(compute_metrics(state)), ROUND_FIELDS)
    if kind == "responses":
        return rows_to_csv(response_rows(state), RESPONSE_FIELDS)
    raise ValueError(f"unknown export kind: {kind!r} (expected 'rounds' or 'responses')")
