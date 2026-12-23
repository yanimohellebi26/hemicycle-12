"""Debate orchestrator — the Foreman (spec §7).

Runs structured rounds: builds each agent's prompt, fires all agents in PARALLEL
(bounded by the router's per-provider semaphores), validates JSON with a single
correction retry, then checks convergence. State is immutable: each round returns
a new DebateState.
"""

from __future__ import annotations

import asyncio
import random
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable, Mapping, Sequence
from typing import TYPE_CHECKING

import structlog
from pydantic import ValidationError

from src.agents.prompt_builder import build_user_prompt
from src.models.agent_response import AgentResponse, RagCitation, ServedCall, Vote
from src.models.debate import AgentFailure, DebateConfig, DebateState, RoundState, SystemConfig
from src.orchestrator.json_extract import parse_agent_response
from src.rag import ground_citations
from src.router import LLMRouter, RouterError

if TYPE_CHECKING:
    from src.rag import RagPipeline

logger = structlog.get_logger(__name__)

_CORRECTION = (
    "\n\nTa reponse precedente n'etait pas un JSON valide conforme au schema. "
    "Renvoie UNIQUEMENT l'objet JSON, rien d'autre."
)


class DebateOrchestrator:
    """Coordinates one debate run end-to-end."""

    def __init__(
        self,
        router: LLMRouter,
        agents: Sequence[SystemConfig],
        config: DebateConfig,
        debate_id: str | None = None,
        rag: RagPipeline | None = None,
        neighbors: Mapping[int, set[int]] | None = None,
        peer_labels: Mapping[int, Mapping[int, str]] | None = None,
    ) -> None:
        """``neighbors`` : réseau de lecture imposé (agent -> agents lus), à la place du
        tirage au hasard de ``visible_peer_count``. ``peer_labels`` : pour un agent, le
        lien qui l'unit à certains des agents qu'il lit (« ta conjointe »)."""
        self._router = router
        self._agents = tuple(sorted(agents, key=lambda a: a.agent_id))
        self._agent_ids = {a.agent_id for a in self._agents}
        if not self._agents or len(self._agent_ids) != len(self._agents):
            raise ValueError("Population must be nonempty with unique agent ids")
        if config.convergence_threshold > len(self._agents):
            raise ValueError("Convergence threshold exceeds population size")
        self._config = config
        self._debate_id = debate_id or uuid.uuid4().hex[:12]
        self._rag = rag
        self._citations: tuple[RagCitation, ...] = ()
        ids = tuple(a.agent_id for a in self._agents)
        self._peer_labels = {a: dict(v) for a, v in (peer_labels or {}).items()}
        self._neighbors: dict[int, set[int]] = {}
        if neighbors is not None:
            if set(neighbors) != self._agent_ids:
                raise ValueError("Network must list every agent of the population")
            for agent_id, peers in neighbors.items():
                if not set(peers) <= self._agent_ids:
                    raise ValueError("Network links must stay inside the population")
                self._neighbors[agent_id] = set(peers) | {agent_id}
        elif config.visible_peer_count is not None:
            for index, agent_id in enumerate(ids):
                rng = random.Random(f"{config.seed}:{agent_id}")
                # Sample indices without building a new population-sized list per agent.
                chosen = rng.sample(range(len(ids) - 1), min(config.visible_peer_count, len(ids) - 1))
                self._neighbors[agent_id] = {
                    ids[i if i < index else i + 1] for i in chosen
                } | {agent_id}

    async def run(
        self,
        on_round: Callable[[DebateState], Awaitable[None]] | None = None,
        *,
        initial_rounds: Sequence[RoundState] = (),
    ) -> DebateState:
        """Run up to max_rounds, optionally stopping at the configured threshold.

        `on_round` (optional) is awaited after each round with the cumulative
        state — used by the API to stream rounds + metrics live.

        `initial_rounds` : tours déjà joués, repris tels quels (point de branchement). Le
        débat continue au tour suivant : plusieurs conditions partent ainsi des mêmes
        opinions initiales.
        """
        state = DebateState(
            debate_id=self._debate_id, config=self._config, rounds=tuple(initial_rounds)
        )
        if self._rag is not None and self._config.use_rag:
            self._citations = tuple(
                self._rag.retrieve(
                    self._config.question,
                    top_k=self._config.rag_top_k,
                    topic=self._config.topic_id,
                )
            )
            logger.info(
                "rag_context_loaded", debate_id=self._debate_id, citations=len(self._citations)
            )
        for round_num in range(len(state.rounds), self._config.max_rounds):
            round_state = await self._run_round(state, round_num)
            converged = self._is_converged(round_state)
            state = state.with_round(round_state, converged=converged)
            logger.info(
                "round_complete",
                debate_id=state.debate_id,
                round=round_num,
                converged=converged,
                tally={v.value: c for v, c in round_state.vote_tally().items()},
            )
            if on_round is not None:
                await on_round(state)
            if converged and self._config.stop_on_convergence:
                break
        return state

    async def run_in_turn(self, order: Sequence[int]) -> AsyncIterator[RoundState]:
        """One round where agents speak one after the other, in ``order``.

        Each agent reads those who spoke before it, unlike `run`, where a round is
        played in parallel. Yields the round as it stands after each turn.
        """
        by_id = {a.agent_id: a for a in self._agents}
        if sorted(order) != sorted(by_id):
            raise ValueError("Speaking order must list every agent once")
        current = RoundState(round_num=0)
        for agent_id in order:
            state = DebateState(
                debate_id=self._debate_id,
                config=self._config,
                rounds=(current,) if current.responses else (),
            )
            outcome = await self._agent_turn(by_id[agent_id], state, 0)
            field = "responses" if isinstance(outcome, AgentResponse) else "failures"
            current = current.model_copy(update={field: (*getattr(current, field), outcome)})
            yield current

    async def _run_round(self, state: DebateState, round_num: int) -> RoundState:
        history = state.rounds
        if self._config.history_rounds is not None:
            history = history[-self._config.history_rounds:]
        indexed = [(rs, {r.agent_id: r for r in rs.responses}) for rs in history]

        def visible_state(agent_id: int) -> DebateState:
            if agent_id not in self._neighbors:
                return state.model_copy(update={"rounds": history})
            neighbors = sorted(self._neighbors[agent_id])
            rounds = tuple(
                rs.model_copy(update={
                    "responses": tuple(by_id[i] for i in neighbors if i in by_id),
                    "failures": (),
                }) for rs, by_id in indexed
            )
            return state.model_copy(update={"rounds": rounds})

        outcomes: list[AgentResponse | AgentFailure] = []
        # Only a bounded number of tasks exists at once, not one task per citizen.
        width = self._config.max_concurrent_agents
        for start in range(0, len(self._agents), width):
            batch = self._agents[start:start + width]
            outcomes.extend(await asyncio.gather(*(
                self._agent_turn(agent, visible_state(agent.agent_id), round_num)
                for agent in batch
            )))
        return RoundState(
            round_num=round_num,
            responses=tuple(r for r in outcomes if isinstance(r, AgentResponse)),
            failures=tuple(r for r in outcomes if isinstance(r, AgentFailure)),
        )

    async def _agent_turn(
        self, agent: SystemConfig, state: DebateState, round_num: int
    ) -> AgentResponse | AgentFailure:
        base_prompt = build_user_prompt(
            agent,
            self._config.question,
            state,
            round_num,
            self._citations,
            peer_labels=self._peer_labels.get(agent.agent_id),
        )
        reason = "invalid_response"
        for attempt in range(2):  # first try + one JSON-correction retry
            prompt = base_prompt if attempt == 0 else base_prompt + _CORRECTION
            try:
                result = await self._router.complete(
                    agent,
                    prompt,
                    temperature=self._config.temperature,
                    max_tokens=agent.max_tokens or self._config.max_tokens,
                    json_mode=agent.json_mode,
                )
                response = parse_agent_response(
                    result.content, agent_id=agent.agent_id, round_num=round_num
                )
                if any(i not in self._agent_ids or i == agent.agent_id for i in response.target_agents):
                    raise ValueError("Targets must be other members of this population")
                return response.model_copy(update={
                    "rag_citations": ground_citations(response.rag_citations, self._citations),
                    "served": ServedCall(
                        model=result.model,
                        host=result.served_by,
                        used_fallback=result.used_fallback,
                        input_tokens=result.input_tokens,
                        output_tokens=result.output_tokens,
                        cost_usd=result.cost_usd,
                    ),
                })
            except (ValueError, ValidationError) as exc:
                logger.warning(
                    "agent_parse_failed",
                    agent_id=agent.agent_id,
                    round=round_num,
                    attempt=attempt,
                    error=str(exc),
                )
            except RouterError as exc:
                reason = "router_error"
                logger.warning(
                    "agent_router_failed",
                    agent_id=agent.agent_id,
                    round=round_num,
                    error=str(exc),
                )
                break  # provider chain down; correction won't help

        return AgentFailure(
            agent_id=agent.agent_id,
            round=round_num,
            reason=reason,
            attempts=attempt + 1,
        )

    def _is_converged(self, round_state: RoundState) -> bool:
        """Consensus when one decisive vote (pour/contre) reaches the threshold (abstentions ignored)."""
        tally = round_state.vote_tally()
        decisive = max(tally[Vote.POUR], tally[Vote.CONTRE])
        return decisive >= self._config.convergence_threshold
