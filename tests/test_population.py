"""Population scaling and missing-data regression tests; no provider calls."""

import argparse
import asyncio
import csv
import io
import json

import pytest
from scripts.pilot_population import OfflineRouter, population, run_pilot
from src.agents.prompt_builder import build_transcript
from src.analytics.export import debate_to_csv
from src.analytics.summary import compute_metrics
from src.config_loader import load_agents
from src.models.agent_response import AgentResponse, Vote
from src.models.debate import AgentFailure, DebateConfig, DebateState, RoundState, VoteMode
from src.orchestrator import DebateOrchestrator
from src.router import RouterError


def config(count=50, **kwargs):
    return DebateConfig(topic_id="test", question="test?", convergence_threshold=count, **kwargs)


async def test_thousand_agents_bounded_concurrency_and_fixed_horizon():
    class TrackingRouter(OfflineRouter):
        active = 0
        peak = 0

        async def complete(self, *args, **kwargs):
            self.active += 1
            self.peak = max(self.peak, self.active)
            await asyncio.sleep(0)
            try:
                return await super().complete(*args, **kwargs)
            finally:
                self.active -= 1

    router = TrackingRouter(42, 2000)
    cfg = config(1, max_rounds=2, stop_on_convergence=False,
                 max_concurrent_agents=7, visible_peer_count=3, history_rounds=1)
    state = await DebateOrchestrator(router, population(1000), cfg).run()
    assert len(state.rounds) == 2
    assert all(len(r.responses) == 1000 for r in state.rounds)
    assert router.peak == 7
    assert router.calls == 2000
    assert router.max_prompt_chars < 4000


async def test_failures_export_without_votes_and_survive_json_roundtrip():
    state = await DebateOrchestrator(
        OfflineRouter(42, 100, fail_every=2), population(50), config(max_rounds=1)
    ).run()
    assert DebateState.model_validate_json(state.model_dump_json()) == state
    rs = state.rounds[0]
    assert len(rs.failures) == 25
    assert sum(rs.vote_tally().values()) == 25
    metrics = compute_metrics(state)
    assert metrics.rounds[0].missing_responses == 25
    rows = list(csv.DictReader(io.StringIO(debate_to_csv(state, kind="responses"))))
    assert len(rows) == 50
    missing = [r for r in rows if r["status"] == "missing"]
    assert len(missing) == 25
    assert all(r["vote"] == r["conviction_score"] == "" for r in missing)


async def test_router_outage_is_missing_not_abstention():
    class BrokenRouter:
        async def complete(self, *args, **kwargs):
            raise RouterError("offline")

    state = await DebateOrchestrator(BrokenRouter(), population(2), config(2, max_rounds=1)).run()
    assert not state.rounds[0].responses
    assert all(f.reason == "router_error" for f in state.rounds[0].failures)
    assert compute_metrics(state).rounds[0].convergence_index is None


def test_load_sparse_and_large_ids_and_reject_duplicate_or_empty(tmp_path):
    path = tmp_path / "agents.yaml"
    agents = [population(1)[0].model_copy(update={"agent_id": i}).model_dump() for i in [7, 10000]]
    path.write_text(json.dumps({"agents": agents}))
    assert [a.agent_id for a in load_agents(path)] == [7, 10000]
    for invalid in [[], [agents[0], agents[0]]]:
        path.write_text(json.dumps({"agents": invalid}))
        with pytest.raises(ValueError, match="nonempty population with unique ids"):
            load_agents(path)


def test_population_validation():
    for agents in [(), (population(1)[0], population(1)[0])]:
        with pytest.raises(ValueError, match="Population"):
            DebateOrchestrator(OfflineRouter(42, 5), agents, config(1))
    with pytest.raises(ValueError, match="threshold"):
        DebateOrchestrator(OfflineRouter(42, 5), population(1), config(2))


def test_missing_round_does_not_create_a_flip_and_secret_ballots_are_hidden():
    state = DebateState(debate_id="test", config=config(1))
    for index, vote in enumerate([Vote.POUR, None, Vote.CONTRE]):
        response = AgentResponse(agent_id=1, round=index, position="p", conviction_score=5, vote=vote) if vote else None
        state = state.with_round(RoundState(
            round_num=index, responses=(response,) if response else (),
            failures=() if response else (AgentFailure(agent_id=1, round=index, reason="router_error", attempts=1),),
        ))
    assert compute_metrics(state).flip_rate[1] is None
    assert "vote pour" not in build_transcript(state)
    public = state.model_copy(update={"config": state.config.model_copy(update={"vote_mode": VoteMode.PUBLIC})})
    assert "vote pour" in build_transcript(public)


async def test_unknown_targets_are_rejected():
    class InvalidTargetRouter(OfflineRouter):
        async def complete(self, *args, **kwargs):
            result = await super().complete(*args, **kwargs)
            data = json.loads(result.content)
            data["target_agents"] = [999]
            return result.model_copy(update={"content": json.dumps(data)})

    state = await DebateOrchestrator(InvalidTargetRouter(42, 4), population(2), config(2, max_rounds=1)).run()
    assert len(state.rounds[0].failures) == 2


async def test_pilot_artifacts_reproducible_and_not_overwritten(tmp_path):
    args = argparse.Namespace(
        agents=5, rounds=2, concurrency=2, seed=42, max_calls=20,
        fail_every=2, output=tmp_path / "first",
    )
    first = await run_pilot(args)
    with pytest.raises(FileExistsError):
        await run_pilot(args)
    args.output = tmp_path / "second"
    second = await run_pilot(args)
    from pathlib import Path

    first_dir, second_dir = Path(first["output"]), Path(second["output"])
    assert (first_dir / "manifest.json").read_bytes() == (second_dir / "manifest.json").read_bytes()
    assert (first_dir / "rounds.jsonl").read_bytes() == (second_dir / "rounds.jsonl").read_bytes()
    assert first["api_cost_usd"] == 0
    assert first["calls"] == 14
    assert first["missing_responses"] == 4
