"""Vérifie les modèles de ``config/agents.yaml`` par de vrais appels (très courts).

    uv run python -m scripts.smoke_router 6        # un commissaire : un appel
    uv run python -m scripts.smoke_router --tous   # les douze, en parallèle : douze appels

``--tous`` se termine en erreur si un commissaire ne répond pas ou répond par son modèle
de repli : à lancer avant d'enregistrer une séance à douze modèles. Coût constaté le
22 décembre 2026 : moins d'un centime. ``--replis`` teste aussi chaque modèle de repli.
"""

from __future__ import annotations

import argparse
import asyncio

from src.config_loader import load_agents
from src.models.debate import SystemConfig
from src.router import LiteLLMRouter, RouterError

QUESTION = (
    "Faut-il abroger la retraite a 64 ans pour revenir a 60 ans ? "
    'Reponds en JSON : {"vote": "pour" | "contre" | "abstention", "raison": "<une phrase>"}'
)


async def probe(router: LiteLLMRouter, agent: SystemConfig) -> tuple[bool, str]:
    """Un appel. Vrai si le modèle principal a répondu lui-même, avec un texte."""
    head = f"{agent.agent_id:>2}  {agent.model:<48}"
    try:
        result = await router.complete(
            agent, QUESTION, temperature=0.7, max_tokens=agent.max_tokens or 500,
            json_mode=agent.json_mode,
        )  # fmt: skip
    except RouterError as exc:
        return False, f"{head} ECHEC  {str(exc)[:160]}"
    ok = not result.used_fallback and bool(result.content.strip())
    state = "ok   " if ok else "REPLI" if result.used_fallback else "VIDE "
    return ok, (
        f"{head} {state}  {result.model} ({result.served_by or 'direct'}), "
        f"{result.input_tokens}+{result.output_tokens} jetons, {result.cost_usd:.5f} $ : "
        f"{' '.join(result.content.split())[:70]}"
    )


async def main(ids: list[int], fallbacks: bool) -> int:
    agents = {a.agent_id: a for a in load_agents()}
    unknown = [i for i in ids if i not in agents]
    if unknown:
        raise SystemExit(f"commissaires inconnus : {unknown}")
    targets = [agents[i] for i in ids] or list(agents.values())
    if fallbacks:  # chaque modèle de repli, une fois, comme s'il était le principal
        by_model = {a.fallback_model: a for a in targets if a.fallback_model}
        targets += [
            a.model_copy(update={
                "model": model, "provider": model.split("/", 1)[0], "fallback_model": None,
                "provider_routing": (), "reasoning_effort": None, "max_tokens": 1500,
            })
            for model, a in by_model.items()
        ]  # fmt: skip
    router = LiteLLMRouter()
    results = await asyncio.gather(*(probe(router, a) for a in targets))
    for _, line in results:
        print(line)
    failed = sum(not ok for ok, _ in results)
    print(f"{len(results) - failed} sur {len(results)} sans repli, {router.stats['cost_usd']:.4f} $")
    return 1 if failed else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("commissaires", nargs="*", type=int)
    ap.add_argument("--tous", action="store_true", help="les douze commissaires")
    ap.add_argument("--replis", action="store_true", help="tester aussi les modèles de repli")
    args = ap.parse_args()
    if not args.commissaires and not args.tous:
        ap.error("donner un numéro de commissaire, ou --tous")
    raise SystemExit(asyncio.run(main(args.commissaires, args.replis)))
