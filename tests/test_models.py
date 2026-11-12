"""Tests for the core data contracts (spec §7.2)."""

import pytest
from pydantic import ValidationError
from src.models.agent_response import AgentResponse, RagCitation, Vote
from src.models.debate import DebateConfig, DebateState, RoundState


def _resp(agent_id: int, conviction: int, vote: Vote = Vote.POUR) -> AgentResponse:
    return AgentResponse(
        agent_id=agent_id,
        round=0,
        position="Pour l'adoption du texte",
        conviction_score=conviction,
        vote=vote,
    )


class TestAgentResponse:
    def test_valid_response_parses(self):
        resp = AgentResponse(
            agent_id=1,
            round=2,
            position="Pour le retour a la retraite a 60 ans",
            conviction_score=7,
            target_agents=[2, 9],
            arguments=["Justice sociale", "Penibilite"],
            rag_citations=[RagCitation(source="COR", excerpt="...")],
            vote=Vote.POUR,
            position_changed=True,
            change_reason="Chiffrage COR actualise",
        )
        assert resp.conviction_score == 7
        assert resp.vote is Vote.POUR

    def test_is_immutable(self):
        resp = _resp(1, 5)
        with pytest.raises(ValidationError):
            resp.conviction_score = 9  # frozen

    @pytest.mark.parametrize("score", [0, 11, -1])
    def test_conviction_out_of_range_rejected(self, score):
        with pytest.raises(ValidationError):
            _resp(1, score)

    def test_target_agent_out_of_range_rejected(self):
        with pytest.raises(ValidationError):
            AgentResponse(
                agent_id=1,
                round=0,
                position="x",
                conviction_score=5,
                target_agents=[13],
                vote=Vote.ABSTENTION,
            )

    def test_change_reason_required_when_changed(self):
        with pytest.raises(ValidationError):
            AgentResponse(
                agent_id=1,
                round=1,
                position="x",
                conviction_score=5,
                vote=Vote.POUR,
                position_changed=True,
            )

    def test_extra_fields_forbidden(self):
        with pytest.raises(ValidationError):
            AgentResponse.model_validate(
                {
                    "agent_id": 1,
                    "round": 0,
                    "position": "x",
                    "conviction_score": 5,
                    "vote": "pour",
                    "unexpected": True,
                }
            )


class TestRoundState:
    def test_vote_tally(self):
        rs = RoundState(
            round_num=0,
            responses=(
                _resp(1, 5, Vote.POUR),
                _resp(2, 6, Vote.CONTRE),
                _resp(3, 7, Vote.POUR),
            ),
        )
        tally = rs.vote_tally()
        assert tally[Vote.POUR] == 2
        assert tally[Vote.CONTRE] == 1
        assert tally[Vote.ABSTENTION] == 0

    def test_conviction_vector_ordered_by_id(self):
        rs = RoundState(
            round_num=0,
            responses=(_resp(3, 7), _resp(1, 5), _resp(2, 6)),
        )
        assert rs.conviction_vector() == (5, 6, 7)


class TestDebateState:
    def test_with_round_is_immutable_append(self):
        cfg = DebateConfig(topic_id="L1", question="Retraite a 60 ans ?")
        state = DebateState(debate_id="d1", config=cfg)
        rs = RoundState(round_num=0, responses=(_resp(1, 5),))

        new_state = state.with_round(rs, converged=False)

        assert state.current_round == 0  # original untouched
        assert new_state.current_round == 1
        assert new_state.rounds[0] is rs
