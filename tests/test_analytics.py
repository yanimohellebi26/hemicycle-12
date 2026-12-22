"""Tests for the analytics engine (spec §8): influence graph, polarization, flips."""

from src.analytics import (
    build_influence_graph,
    compute_metrics,
    flip_rate_by_agent,
    influence_centrality,
    most_influential,
)
from src.models.agent_response import AgentResponse, Vote
from src.models.debate import DebateConfig, DebateState, RoundState


def _r(agent_id, conviction, vote, targets=(), *, round_num=0):
    return AgentResponse(
        agent_id=agent_id,
        round=round_num,
        position="p",
        conviction_score=conviction,
        target_agents=list(targets),
        vote=vote,
    )


class TestInfluenceGraph:
    def test_edges_from_citations(self):
        responses = [_r(1, 5, Vote.POUR, targets=[2, 3]), _r(2, 5, Vote.POUR, targets=[1])]
        g = build_influence_graph(responses, [1, 2, 3])
        assert g.number_of_nodes() == 3
        assert g.has_edge(1, 2) and g.has_edge(1, 3) and g.has_edge(2, 1)

    def test_self_citation_ignored(self):
        g = build_influence_graph([_r(1, 5, Vote.POUR, targets=[1, 2])], [1, 2])
        assert not g.has_edge(1, 1)
        assert g.has_edge(1, 2)

    def test_most_cited_is_most_influential(self):
        # Everyone cites agent 3 -> agent 3 should top PageRank.
        responses = [
            _r(1, 5, Vote.POUR, targets=[3]),
            _r(2, 5, Vote.POUR, targets=[3]),
            _r(3, 5, Vote.POUR, targets=[1]),
        ]
        g = build_influence_graph(responses, [1, 2, 3])
        assert most_influential(g) == 3

    def test_empty_graph_centrality(self):
        g = build_influence_graph([], [1, 2])
        cent = influence_centrality(g)
        assert set(cent) == {1, 2}


class TestFlipRate:
    def test_flip_rate_counts_vote_changes(self):
        cfg = DebateConfig(topic_id="L1", question="q")
        state = DebateState(debate_id="d", config=cfg)
        # Agent 1 flips every round, agent 2 stays put.
        state = state.with_round(
            RoundState(round_num=0, responses=(_r(1, 5, Vote.POUR), _r(2, 5, Vote.CONTRE)))
        )
        state = state.with_round(
            RoundState(
                round_num=1,
                responses=(
                    _r(1, 5, Vote.CONTRE, round_num=1),
                    _r(2, 5, Vote.CONTRE, round_num=1),
                ),
            )
        )
        state = state.with_round(
            RoundState(
                round_num=2,
                responses=(
                    _r(1, 5, Vote.POUR, round_num=2),
                    _r(2, 5, Vote.CONTRE, round_num=2),
                ),
            )
        )
        flips = flip_rate_by_agent(state)
        assert flips[1] == 1.0  # changed on both transitions
        assert flips[2] == 0.0  # never changed


def _debate(*rounds):
    """State from rounds given as [(vote, conviction), ...], agents numbered from 1."""
    state = DebateState(debate_id="d", config=DebateConfig(topic_id="L1", question="q"))
    for n, answers in enumerate(rounds):
        responses = tuple(_r(i, c, v, round_num=n) for i, (v, c) in enumerate(answers, start=1))
        state = state.with_round(RoundState(round_num=n, responses=responses))
    return state


class TestSignedOpinions:
    """Convergence and polarization follow the votes, not the convictions alone."""

    def test_even_split_at_equal_conviction_is_fully_polarized(self):
        metrics = compute_metrics(_debate([(Vote.POUR, 9)] * 6 + [(Vote.CONTRE, 9)] * 6)).rounds[0]
        assert metrics.polarization == 1.0
        assert metrics.consensus == 0.5

    def test_identical_votes_are_a_consensus_without_polarization(self):
        same = [(Vote.CONTRE, 9)] * 12
        metrics = compute_metrics(_debate(same, same)).rounds[-1]
        assert metrics.polarization == 0.0
        assert metrics.consensus == 1.0
        assert metrics.convergence_index == 1.0

    def test_measures_stay_put_when_votes_do(self):
        # Published session: 7 for and 5 against at every round, convictions going from
        # 9 to a mix of 9 and 10. On convictions alone, polarization went from 0.17 to 1.
        start = [(Vote.POUR, 9)] * 7 + [(Vote.CONTRE, 9)] * 5
        end = [(Vote.POUR, 9)] * 4 + [(Vote.POUR, 10)] * 3 + [(Vote.CONTRE, 10)] * 5
        first, last = compute_metrics(_debate(start, end)).rounds
        assert last.polarization == first.polarization
        assert abs(last.convergence_index) < 0.2

    def test_joining_the_other_camp_converges(self):
        start = [(Vote.POUR, 9)] * 6 + [(Vote.CONTRE, 9)] * 6
        end = [(Vote.POUR, 9)] * 11 + [(Vote.CONTRE, 9)]
        first, last = compute_metrics(_debate(start, end)).rounds
        assert last.convergence_index > 0.5
        assert last.polarization < first.polarization


class TestComputeMetrics:
    def test_full_bundle(self):
        cfg = DebateConfig(topic_id="L1", question="q")
        state = DebateState(debate_id="dbg", config=cfg)
        r0 = RoundState(
            round_num=0,
            responses=(
                _r(1, 8, Vote.POUR, targets=[3]),
                _r(2, 3, Vote.CONTRE, targets=[3]),
                _r(3, 5, Vote.ABSTENTION),
            ),
        )
        state = state.with_round(r0, converged=False)

        m = compute_metrics(state)

        assert m.debate_id == "dbg"
        assert m.n_rounds == 1
        assert len(m.rounds) == 1
        assert m.rounds[0].votes == {"pour": 1, "contre": 1, "abstention": 1}
        assert m.most_influential_agent == 3  # cited by both 1 and 2
        assert set(m.centrality) == {1, 2, 3}
