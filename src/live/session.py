"""Déroulé d'une séance en direct, en événements que la page affiche au fil de l'eau.

    ouverture -> (parole -> reponse | absence) x 12 -> cloture
                                                    -> erreur, à tout moment

L'orchestrateur, les personas, les prompts, le contrat JSON et les mesures sont ceux du
projet. Deux différences avec les séances enregistrées : un seul tour, et la parole passe
de l'un à l'autre dans un ordre tiré au sort, chacun lisant ceux qui ont parlé avant lui.
"""

from __future__ import annotations

import asyncio
import random
import time
from collections.abc import AsyncIterator, Sequence

from src.analytics import compute_metrics
from src.config_loader import build_debate_config, with_model
from src.models.debate import Configuration, DebateState, SystemConfig
from src.orchestrator import DebateOrchestrator
from src.router.base import LLMRouter

DEADLINE_S = 75.0
MAX_TOKENS = 900
# Des réponses courtes : la séance se lit pendant qu'elle se joue.
BRIEF = "Sois bref : deux arguments au plus, d'une phrase courte chacun."
# Au-delà, le modèle est en panne : mieux vaut passer tout de suite à la séance enregistrée.
MAX_FAILURES = 3

INTERRUPTED = "Le modèle a manqué trop de réponses."
TOO_LONG = "La séance a dépassé le temps prévu."


async def play(
    router: LLMRouter,
    agents: Sequence[SystemConfig],
    topic_id: str,
    model: str,
    *,
    deadline_s: float = DEADLINE_S,
    rng: random.Random | None = None,
) -> AsyncIterator[dict]:
    """Joue la séance et produit ses événements ; une panne du modèle est un événement."""
    order = [a.agent_id for a in agents]
    (rng or random.Random()).shuffle(order)
    config = build_debate_config(
        topic_id,
        configuration=Configuration.A_HOMOGENEOUS,
        max_rounds=1,
        max_tokens=MAX_TOKENS,
        convergence_threshold=min(10, len(agents)),
    )
    started = time.monotonic()

    def elapsed() -> float:
        return round(time.monotonic() - started, 1)

    members = [
        with_model(a, f"vertex/{model}").model_copy(update={"prompt_suffix": BRIEF})
        for a in agents
    ]
    orchestrator = DebateOrchestrator(router, members, config)
    yield {"type": "ouverture", "sujet": topic_id, "modele": model, "ordre": order}
    turns = orchestrator.run_in_turn(order)
    state = DebateState(debate_id="direct", config=config)
    for agent_id in order:
        yield {"type": "parole", "agent_id": agent_id, "t": elapsed()}
        try:
            async with asyncio.timeout(max(0.0, deadline_s - (time.monotonic() - started))):
                current = await anext(turns)
        except TimeoutError:
            yield {"type": "erreur", "message": TOO_LONG, "t": elapsed()}
            return
        state = state.model_copy(update={"rounds": (current,)})
        if current.responses and current.responses[-1].agent_id == agent_id:
            answer = current.responses[-1].model_dump(mode="json")
            yield {"type": "reponse", "reponse": answer, "t": elapsed()}
        else:
            yield {"type": "absence", "agent_id": agent_id, "t": elapsed()}
        if len(current.failures) >= MAX_FAILURES:
            yield {"type": "erreur", "message": INTERRUPTED, "t": elapsed()}
            return
    served = [r.served for r in state.rounds[0].responses if r.served]
    yield {
        "type": "cloture",
        "t": elapsed(),
        "mesures": compute_metrics(state).model_dump(mode="json"),
        "cout_usd": round(sum(s.cost_usd for s in served), 4),
        "jetons": sum(s.input_tokens + s.output_tokens for s in served),
    }
