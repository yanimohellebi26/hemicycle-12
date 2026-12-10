"""Manual smoke test — runs a REAL mini-debate with free agents only.

Defaults to agents 5, 7, 9 (all Groq, FREE) so you can watch the table turn
without spending. Pass agent ids to customise.

    uv run python scripts/smoke_debate.py                # agents 5,7,9 / 2 rounds
    uv run python scripts/smoke_debate.py 5 7 9 6        # + Gemini (free)

`--modele` makes every selected agent speak through one model (persona and RAG
unchanged, no fallback), e.g. a cheap OpenRouter model when Groq is unavailable:

    uv run python scripts/smoke_debate.py --modele openrouter/meta-llama/llama-3.1-8b-instruct \
        --hebergeur deepinfra
"""

from __future__ import annotations

import argparse
import asyncio

from src.analytics import compute_metrics
from src.config_loader import build_debate_config, load_agents
from src.models.debate import Configuration, SystemConfig
from src.orchestrator import DebateOrchestrator
from src.router import LiteLLMRouter

DEFAULT_FREE_AGENTS = [5, 7, 9]


def with_model(agent: SystemConfig, model: str, hosts: tuple[str, ...]) -> SystemConfig:
    """Same commissioner (persona, system prompt), served by ``model`` with no fallback."""
    return agent.model_copy(update={
        "model": model,
        "provider": model.split("/", 1)[0],
        "fallback_model": None,
        "json_mode": True,
        "prompt_suffix": "",
        "max_tokens": None,
        "provider_routing": hosts,
        "reasoning_effort": None,
    })


async def main(agent_ids: list[int], model: str | None = None, hosts: tuple[str, ...] = ()) -> None:
    all_agents = {a.agent_id: a for a in load_agents()}
    agents = [all_agents[i] for i in agent_ids]
    if model:
        agents = [with_model(a, model, hosts) for a in agents]

    # Small debate: 2 rounds, consensus = all selected agents agree.
    config = build_debate_config(
        "L1",
        configuration=Configuration.B_HETEROGENEOUS,
        max_rounds=2,
        convergence_threshold=len(agents),
        max_tokens=400,
    )

    print(f"Debat L1 — {config.question}")
    print(f"Agents: {[f'{a.agent_id}:{a.archetype}' for a in agents]}")
    print(f"Modeles: {sorted({a.model for a in agents})}\n")

    router = LiteLLMRouter()
    state = await DebateOrchestrator(router, agents, config).run()

    for rs in state.rounds:
        print(f"\n===== TOUR {rs.round_num} =====")
        for r in sorted(rs.responses, key=lambda x: x.agent_id):
            print(f"  [Agent {r.agent_id}] vote={r.vote.value} conv={r.conviction_score}/10")
            print(f"     position: {r.position}")
        tally = rs.vote_tally()
        print(f"  -> votes: { {v.value: c for v, c in tally.items()} }")

    print(f"\nConverged: {state.converged} in {state.current_round} round(s).")

    m = compute_metrics(state)
    print("\n===== METRIQUES (spec §8) =====")
    for rm in m.rounds:
        ic = f"{rm.convergence_index:+.2f}" if rm.convergence_index is not None else "N/A"
        print(
            f"  Tour {rm.round_num}: IC={ic} "
            f"entropie={rm.shannon_entropy:.2f} polarisation={rm.polarization:.2f} "
            f"conviction_moy={rm.mean_conviction:.1f} votes={rm.votes}"
        )
    print(f"  Agent le plus influent (PageRank): {m.most_influential_agent}")
    print(f"  Communautes detectees: {[list(c) for c in m.communities]}")
    print(f"  Flip rates: { {k: round(v, 2) if v is not None else None for k, v in m.flip_rate.items()} }")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("agents", nargs="*", type=int, help="identifiants des commissaires")
    parser.add_argument("--modele", help="identifiant LiteLLM joue par tous les agents choisis")
    parser.add_argument(
        "--hebergeur", action="append", default=[],
        help="OpenRouter : hebergeur impose, sans repli (repetable)",
    )
    args = parser.parse_args()
    asyncio.run(main(args.agents or DEFAULT_FREE_AGENTS, args.modele, tuple(args.hebergeur)))
