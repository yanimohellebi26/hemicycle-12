"""Enregistre une séance réelle de la commission pour la relecture sans clé d'API.

La séance passe par ``DebateService``, comme depuis le tableau de bord : le fichier
écrit contient les messages que la page reçoit par WebSocket (un par tour, puis la
clôture), chacun avec le temps réel écoulé ``t`` en secondes. ``frontend/index.html``
les rejoue sur le site statique (``scripts/build_demo_site.py``), avec ``?relecture``,
ou quand aucune API ne répond.

    # Configuration A : un seul modèle, sans document (36 appels, environ un centime)
    uv run python -m scripts.record_demo --modele openrouter/qwen/qwen3-235b-a22b-2507 \
        --hebergeur deepinfra
    # Configuration C : les douze modèles de config/agents.yaml et le corpus sourcé
    uv run python -m scripts.record_demo --rag --sortie frontend/seance-heterogene.json

L'étiquette A, B ou C est déduite des modèles et de ``--rag``. Chaque réponse garde le
modèle qui l'a produite (``served``) ; ``--sans-repli`` refuse d'écrire une séance où un
modèle de repli a répondu. Lancer ``scripts.smoke_router --tous`` avant une séance C.

    uv run python -m scripts.record_demo --recalculer   # aucun appel de modèle

``--recalculer`` relit une séance enregistrée et refait ses mesures avec le code actuel de
``src/analytics`` ; votes, textes et temps ne changent pas.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import time
from datetime import UTC, datetime
from pathlib import Path

from src.analytics import compute_metrics
from src.api.service import DebateService
from src.config_loader import load_topics
from src.models.debate import DebateConfig, DebateState, RoundState, configuration_of

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "frontend" / "seance-demo.json"


async def record(
    service: DebateService, topic_id: str, rounds: int, *, rag: bool = False, timeout_s: float = 300
) -> dict:
    """Joue une séance avec ``service`` et renvoie ses messages horodatés."""
    configuration = configuration_of((a["model"] for a in service.list_agents()), rag=rag)
    question = load_topics()[topic_id]
    started = datetime.now(UTC)
    t0 = time.monotonic()
    debate_id = await service.start_debate(
        topic_id=topic_id, max_rounds=rounds, configuration=configuration
    )
    queue = service.subscribe(debate_id)  # la tâche n'a pas encore tourné : rien n'est perdu
    messages: list[dict] = []
    while True:
        message = await asyncio.wait_for(queue.get(), timeout=timeout_s)
        messages.append({"t": round(time.monotonic() - t0, 1), **message})
        if message["type"] == "round":
            votes = message["metrics"]["rounds"][-1]["votes"]
            print(f"tour {message['round_num']} à {messages[-1]['t']} s : {votes}")
        if message["type"] in ("complete", "error"):
            break
    if messages[-1]["type"] == "error":
        raise RuntimeError(f"séance en échec : {messages[-1]['error']}")
    return {
        "enregistre_le": started.isoformat(timespec="seconds"),
        "configuration": configuration.value,
        "sujet": topic_id,
        "question": question,
        "tours_max": rounds,
        "duree_s": messages[-1]["t"],
        "agents": service.list_agents(),
        "messages": messages,
    }


def recompute(data: dict) -> dict:
    """La même séance, mesures refaites à partir des réponses enregistrées."""
    state = DebateState(
        debate_id=data["messages"][0]["debate_id"],
        config=DebateConfig(
            topic_id=data["sujet"], question=data["question"], configuration=data["configuration"]
        ),
    )
    messages = []
    for message in data["messages"]:
        if message["type"] == "round":
            state = state.with_round(
                RoundState.model_validate(message["round"]), converged=message["converged"]
            )
            message = message | {"metrics": compute_metrics(state).model_dump(mode="json")}
        messages.append(message)
    return data | {"messages": messages}


def _write(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def build_service(model: str | None, hosts: tuple[str, ...]) -> DebateService:
    from src.config_loader import load_agents, with_model
    from src.router import LiteLLMRouter

    agents = list(load_agents())
    if model:
        agents = [with_model(a, model, hosts) for a in agents]
    return DebateService(LiteLLMRouter(), agents)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sujet", default="L1", help="projet de loi (config/topics.yaml)")
    ap.add_argument("--tours", type=int, default=3)
    ap.add_argument("--modele", help="identifiant LiteLLM joué par les 12 commissaires")
    ap.add_argument("--hebergeur", action="append", default=[],
                    help="OpenRouter : hébergeur imposé, sans repli (répétable)")
    ap.add_argument("--attente-max", type=float, default=300,
                    help="secondes au plus entre deux tours")
    ap.add_argument("--sortie", type=Path, default=OUT)
    ap.add_argument("--rag", action="store_true",
                    help="donner aux commissaires les extraits de data/corpus (configuration C)")
    ap.add_argument("--sans-repli", action="store_true",
                    help="échouer si un modèle de repli a répondu")
    ap.add_argument("--recalculer", action="store_true",
                    help="refaire les mesures de --sortie, sans appel de modèle")
    args = ap.parse_args()

    if args.recalculer:
        _write(args.sortie, recompute(json.loads(args.sortie.read_text())))
        print(f"mesures refaites -> {args.sortie}")
        return

    service = build_service(args.modele, tuple(args.hebergeur))
    data = asyncio.run(
        record(service, args.sujet, args.tours, rag=args.rag, timeout_s=args.attente_max)
    )
    data = {"modele": args.modele, "hebergeurs": args.hebergeur, **data}
    rounds = [m["round"] for m in data["messages"] if m["type"] == "round"]
    responses = [r for rs in rounds for r in rs["responses"]]
    missing = [f for rs in rounds for f in rs["failures"]]
    fallbacks = [r["agent_id"] for r in responses if r["served"]["used_fallback"]]
    cites = [c for r in responses for c in r["rag_citations"]]
    print(
        f"configuration {data['configuration']}, {len(rounds)} tours, {len(responses)} réponses valides, "
        f"{len(missing)} manquantes, {len({r['served']['model'] for r in responses})} modèles, "
        f"replis : {fallbacks or 'aucun'}\n"
        f"{len(cites)} citations, dont {sum(bool(c['verbatim']) for c in cites)} mot pour mot ; "
        f"{data['duree_s']} s, {sum(r['served']['cost_usd'] for r in responses):.4f} $"
    )
    if args.sans_repli and fallbacks:
        refused = args.sortie.with_suffix(".refusee.json")
        _write(refused, data)
        raise SystemExit(f"séance refusée (--sans-repli), gardée dans {refused}")
    _write(args.sortie, data)
    print(f"-> {args.sortie}")


if __name__ == "__main__":
    main()
