"""Offline orchestration pilot. No API credentials, network tools or paid models.

Run: python -m scripts.pilot_population --agents 1000 --rounds 3
The synthetic votes test software behavior, not political or social hypotheses.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import platform
import random
import re
import time
from pathlib import Path

from src.models.debate import DebateConfig, SystemConfig
from src.orchestrator import DebateOrchestrator
from src.router.base import CompletionResult


class OfflineRouter:
    """Deterministic test double; intentionally has no provider client."""

    def __init__(self, seed: int, max_calls: int, fail_every: int = 0):
        self.seed = seed
        self.max_calls = max_calls
        self.fail_every = fail_every
        self.calls = 0
        self.max_prompt_chars = 0

    async def complete(self, agent, prompt, *, temperature, max_tokens, json_mode=True):
        if self.calls >= self.max_calls:
            raise RuntimeError("Offline call budget exhausted")
        self.calls += 1
        self.max_prompt_chars = max(self.max_prompt_chars, len(prompt))
        await asyncio.sleep(0)
        round_num = int(re.search(r"Utilise agent_id=\d+ et round=(\d+)", prompt)[1])
        rng = random.Random(f"{self.seed}:{agent.agent_id}:{round_num}")
        content = json.dumps({
            "agent_id": agent.agent_id,
            "round": round_num,
            "position": "Réponse synthétique de test, sans signification politique.",
            "conviction_score": rng.randint(1, 10),
            "vote": rng.choice(["pour", "contre", "abstention"]),
        })
        if self.fail_every and agent.agent_id % self.fail_every == 0:
            content = "deliberately invalid test output"
        return CompletionResult(agent_id=agent.agent_id, model="offline/synthetic", content=content)


def population(count: int) -> tuple[SystemConfig, ...]:
    if count < 1:
        raise ValueError("Population size must be positive")
    return tuple(SystemConfig(
        agent_id=i,
        archetype=f"Participant synthétique {i}",
        provider="offline",
        model="offline/synthetic",
        system_prompt="Participant de test logiciel ; aucune opinion humaine représentée.",
    ) for i in range(1, count + 1))


async def run_pilot(args: argparse.Namespace) -> dict:
    agents = population(args.agents)
    config = DebateConfig(
        topic_id="OFFLINE",
        question="Test technique de population, sans interprétation politique.",
        max_rounds=args.rounds,
        convergence_threshold=args.agents,
        stop_on_convergence=False,
        max_concurrent_agents=args.concurrency,
        history_rounds=2,
        visible_peer_count=8,
        seed=args.seed,
    )
    router = OfflineRouter(args.seed, args.max_calls, args.fail_every)
    manifest = {
        "schema_version": 1,
        "mode": "offline_synthetic",
        "python_version": platform.python_version(),
        "config": config.model_dump(mode="json"),
        "population": [agent.model_dump(mode="json") for agent in agents],
        "failure_every": args.fail_every,
        "max_calls": args.max_calls,
    }
    root = Path(__file__).resolve().parent.parent
    manifest["source_hashes"] = {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted([*root.joinpath("src").rglob("*.py"), Path(__file__).resolve()])
    }
    digest = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
    output = args.output / digest[:16]
    output.mkdir(parents=True, exist_ok=False)
    (output / "manifest.json").write_text(
        json.dumps({**manifest, "manifest_sha256": digest}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    started = time.perf_counter()
    with (output / "rounds.jsonl").open("w", encoding="utf-8") as log:
        async def checkpoint(state):
            log.write(state.rounds[-1].model_dump_json() + "\n")
            log.flush()

        state = await DebateOrchestrator(
            router, agents, config, debate_id=digest[:16]
        ).run(on_round=checkpoint)
    report = {
        "mode": "offline_synthetic",
        "agents": len(agents),
        "rounds": state.current_round,
        "calls": router.calls,
        "observed_responses": sum(len(r.responses) for r in state.rounds),
        "missing_responses": sum(len(r.failures) for r in state.rounds),
        "max_prompt_chars": router.max_prompt_chars,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "api_cost_usd": 0,
        "output": str(output),
        "votes_per_round": [{v.value: n for v, n in r.vote_tally().items()} for r in state.rounds],
    }
    (output / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agents", type=int, default=50)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--concurrency", type=int, default=20)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--fail-every", type=int, default=0)
    parser.add_argument("--max-calls", type=int, default=1_000_000)
    parser.add_argument("--output", type=Path, default=Path("runs/offline"))
    args = parser.parse_args()
    if min(args.agents, args.rounds, args.concurrency, args.max_calls) < 1 or args.fail_every < 0:
        parser.error("Counts must be positive; fail-every must be nonnegative")
    worst_case = args.rounds * (args.agents + (args.agents // args.fail_every if args.fail_every else 0))
    if worst_case > args.max_calls:
        parser.error(f"Requested run requires {worst_case} calls, above --max-calls")
    print(json.dumps(asyncio.run(run_pilot(args)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
