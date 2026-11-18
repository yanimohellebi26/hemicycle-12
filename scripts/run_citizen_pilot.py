"""Pilote : les mêmes citoyens du recensement débattent d'une mesure, joués par plusieurs modèles.

Hors ligne (gratuit, vérifie la chaîne) : python -m scripts.run_citizen_pilot --hors-ligne
Réel (appels payants, plafonné)        : python -m scripts.run_citizen_pilot --budget-usd 5
Petits modèles (OpenRouter)             : python -m scripts.run_citizen_pilot --panel petits_modeles

Plan :
- N électeurs (24 par défaut), un par ménage, tirés de data/population/france_2000m_g42.
- Un contrôle préalable (un appel minimal par modèle) écarte les modèles indisponibles.
- Un run homogène par modèle disponible : tous les citoyens joués par ce modèle.
- Puis un run mixte : citoyens répartis à parts égales entre les modèles.
- Même mesure, mêmes tours, mêmes citoyens, même graine.
- Aucun modèle de repli : une panne est une réponse manquante.

Sorties dans runs/pilote_citoyens/<horodatage>/ :
- manifest.json, citoyens.json ;
- <run>.json et <run>.rounds.jsonl ;
- reponses.csv, resume.json, rapport.md.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import json
import subprocess
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from src.analytics import compute_metrics
from src.analytics.citizen_pilot import (
    model_agreement,
    profile_groups,
    render_report,
    response_rows,
    summarize_run,
)
from src.analytics.export import debate_to_json
from src.config_loader import build_debate_config
from src.models.debate import SystemConfig, VoteMode
from src.orchestrator import DebateOrchestrator
from src.population.agents import (
    PROMPT_VERSION,
    PanelModel,
    balanced_assignment,
    citizen_agents,
    load_panel,
    load_population,
    prompt_template_sha256,
    select_voters,
    short_label,
)
from src.population.politics import (
    anchor_sentence,
    attitudes_for,
    draw_opinions,
    load_anchor_config,
    load_attitudes,
    opinions_sentence,
    political_anchors,
    stats_sentence,
)
from src.population.render import render_recit
from src.router.base import CompletionResult

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_POPULATION = ROOT / "data" / "population" / "france_2000m_g42"

PANELS = ROOT / "config" / "panels.yaml"
# Espacement minimal entre deux appels d'un même fournisseur (secondes). Gemini gratuit :
# 10 requêtes par minute. Vertex : capacité partagée, les rafales reçoivent des 429.
MIN_INTERVAL_S = {"gemini": 6.5, "vertex": 0.5, "mistral": 1.0}


class TrackingRouter:
    """Délègue au vrai routeur ; compte coût et jetons, et espace les appels par fournisseur."""

    def __init__(self, inner, min_interval_s: dict[str, float] | None = None) -> None:
        self._inner = inner
        self._min_interval = min_interval_s or {}
        self._locks: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)
        self._last: dict[str, float] = {}
        self.cost_usd = 0.0
        self.calls = 0
        self.input_tokens = 0
        self.output_tokens = 0
        self.by_run: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
        self.served_by: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        # (agent, modèle, hébergeurs) -> run : les runs homogènes tournent en parallèle.
        self.run_of_agent: dict[tuple[int, str, tuple[str, ...]], str] = {}

    async def complete(self, agent, prompt, *, temperature, max_tokens, json_mode=True):
        interval = self._min_interval.get(agent.provider)
        if interval:
            async with self._locks[agent.provider]:
                wait = self._last.get(agent.provider, 0.0) + interval - time.monotonic()
                if wait > 0:
                    await asyncio.sleep(wait)
                self._last[agent.provider] = time.monotonic()
        result: CompletionResult = await self._inner.complete(
            agent, prompt, temperature=temperature, max_tokens=max_tokens, json_mode=json_mode
        )
        self.calls += 1
        self.cost_usd += result.cost_usd
        self.input_tokens += result.input_tokens
        self.output_tokens += result.output_tokens
        run = self.run_of_agent.get((agent.agent_id, agent.model, agent.provider_routing), "?")
        identifiant = result.model + (
            f"@{','.join(agent.provider_routing)}" if agent.provider_routing else ""
        )
        if result.served_by:
            self.served_by[f"{run}|{identifiant}"][result.served_by] += 1
        stats = self.by_run[f"{run}|{identifiant}"]
        stats["appels"] += 1
        stats["cout_usd"] += result.cost_usd
        stats["jetons_entree"] += result.input_tokens
        stats["jetons_sortie"] += result.output_tokens
        return result


async def health_check(router, panel, *, offline: bool) -> tuple[list[PanelModel], dict[str, str]]:
    """Un appel minimal par modèle ; écarte ceux qui échouent."""
    if offline:
        return list(panel), {}
    ok, errors = [], {}
    for pm in panel:
        probe = SystemConfig(
            agent_id=1, archetype="test", provider=pm.provider, model=pm.model,
            fallback_model=None, json_mode=pm.json_mode, system_prompt="Test technique.",
            provider_routing=pm.hebergeurs, reasoning_effort=pm.effort_raisonnement,
        )  # fmt: skip
        try:
            await router.complete(
                probe, 'Reponds uniquement par ce JSON : {"ok": true}',
                temperature=0.7, max_tokens=pm.max_tokens or 200, json_mode=pm.json_mode,
            )  # fmt: skip
            ok.append(pm)
            print(f"  disponible   {pm.identifiant}")
        except Exception as exc:  # RouterError, réseau...
            errors[pm.identifiant] = f"{type(exc).__name__}: {str(exc)[:200]}"
            print(f"  indisponible {pm.identifiant} -> {errors[pm.identifiant][:120]}")
    return ok, errors


def _git_commit() -> str | None:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def anchoring(
    args: argparse.Namespace, citizens, by_id
) -> tuple[dict[str, str], dict[str, str], dict[str, dict[str, bool]], str]:
    """Ancrage politique : (vote 2022, phrase ajoutée au profil, opinions tirées, suffixe).

    Le suffixe s'ajoute à l'identifiant du modèle pour distinguer les conditions.
    """
    # Même tirage pour un citoyen quel que soit le modèle.
    anchors: dict[str, str] = {}
    complements: dict[str, str] = {}
    opinions: dict[str, dict[str, bool]] = {}
    if args.ancrage != "aucun":
        anchor_cfg = load_anchor_config()
        anchors = political_anchors(citizens, args.graine, anchor_cfg)
        complements = {
            cid: anchor_sentence(v, by_id[cid].codes.get("SEXE") == "2", anchor_cfg)
            for cid, v in anchors.items()
        }
        # Opinions réelles de l'électorat, sur d'autres questions que la mesure jugée.
        if args.ancrage != "vote2022":
            att_cfg = load_attitudes()
            questions = attitudes_for(args.sujet, att_cfg, domaines=args.opinions_domaines)
            if args.ancrage == "vote2022+opinions":
                opinions = draw_opinions(anchors, args.graine, questions, att_cfg)
                extra = {cid: opinions_sentence(o, questions) for cid, o in opinions.items()}
            else:
                extra = {cid: stats_sentence(v, questions, att_cfg) for cid, v in anchors.items()}
            complements = {cid: f"{text} {extra[cid]}" for cid, text in complements.items()}
    suffix = "" if args.ancrage == "aucun" else f" +{args.ancrage}"
    if args.ancrage not in ("aucun", "vote2022") and args.opinions_domaines == "autres":
        suffix += " (autres domaines)"
    return anchors, complements, opinions, suffix


async def run_pilot(args: argparse.Namespace, router=None) -> Path:
    population = load_population(args.population)
    by_id = {c.citizen_id: c for c in population}
    citizens = select_voters(population, args.citoyens, args.graine)
    anchors, complements, opinions, suffix = anchoring(args, citizens, by_id)
    config = build_debate_config(
        args.sujet,
        max_rounds=args.tours,
        convergence_threshold=len(citizens),
        stop_on_convergence=False,
        vote_mode=VoteMode(args.mode_vote),
        temperature=args.temperature,
        max_tokens=900,
        seed=args.graine,
        frame="panel_citoyen",
        max_concurrent_agents=len(citizens),
        # Chaque citoyen lit l'avis d'un nombre fixe d'autres, tirés au hasard : le coût
        # d'un appel ne grandit pas avec la taille du groupe (23 = groupe de 24 du pilote).
        visible_peer_count=args.voisins,
    )
    if router is None:
        if args.hors_ligne:
            from scripts.pilot_population import OfflineRouter

            inner = OfflineRouter(args.graine, max_calls=100_000)
        else:
            from src.router import LiteLLMRouter

            inner = LiteLLMRouter(
                max_retries=4, base_delay=3.0, timeout=120.0,
                provider_concurrency=args.concurrence,
            )  # fmt: skip
        router = TrackingRouter(inner, {} if args.hors_ligne else MIN_INTERVAL_S)

    stamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    out = args.sortie / (stamp + ("_hors_ligne" if args.hors_ligne else ""))
    print(f"Contrôle des modèles ({'hors ligne' if args.hors_ligne else 'appels réels'}) :")
    full_panel = load_panel(args.panels, args.panel)
    candidates = [
        pm for pm in full_panel
        if pm.provider not in args.exclure and pm.slug not in args.exclure
        and (not args.modeles or pm.slug in args.modeles)
    ]  # fmt: skip
    if not candidates:
        raise SystemExit("aucun modèle retenu dans le panel")
    panel, unavailable = await health_check(router, candidates, offline=args.hors_ligne)
    if not panel:
        raise SystemExit("aucun modèle disponible")
    # Dossier créé seulement si au moins un modèle répond : pas de passe vide.
    out.mkdir(parents=True, exist_ok=False)

    runs: dict[str, list[PanelModel]] = {
        f"homogene_{pm.slug}": [pm] * len(citizens) for pm in panel
    }
    if args.mixte and len(panel) > 1:
        runs["mixte"] = balanced_assignment(len(citizens), panel, args.graine)
    citizens_by_agent = dict(enumerate(citizens, start=1))
    # Plan écrit dès le départ : le tableau de bord web (/projet) suit ainsi un pilote en cours.
    (out / "plan.json").write_text(json.dumps({
        "debut": datetime.now(UTC).isoformat(timespec="seconds"),
        "mode": "hors_ligne" if args.hors_ligne else "appels_reels",
        "sujet": args.sujet, "question": config.question, "tours": args.tours,
        "n_citoyens": len(citizens),
        "panel": args.panel,
        "ancrage": args.ancrage,
        "runs": {k: sorted({pm.identifiant + suffix for pm in v}) for k, v in runs.items()},
        "indisponibles": unavailable,
    }, ensure_ascii=False, indent=1), encoding="utf-8")  # fmt: skip

    (out / "citoyens.json").write_text(json.dumps([
        {"agent_id": i, "citoyen_id": c.citizen_id, "repere": short_label(c),
         **profile_groups(c), "recit": render_recit(c, by_id),
         **({"vote_2022": anchors[c.citizen_id], "ancrage": complements[c.citizen_id]}
            if anchors else {}),
         **({"opinions": opinions[c.citizen_id]} if opinions else {})}
        for i, c in citizens_by_agent.items()
    ], ensure_ascii=False, indent=1), encoding="utf-8")  # fmt: skip

    states: dict[str, object] = {}
    run_meta: dict[str, dict] = {}

    async def one_run(run_id: str, assignment: list[PanelModel]) -> None:
        if router.cost_usd > args.budget_usd:
            print(f"  [{run_id}] sauté : budget de {args.budget_usd} $ atteint")
            return
        agents = citizen_agents(
            citizens, by_id, assignment, style=args.style, complements=complements
        )
        for a in agents:
            router.run_of_agent[(a.agent_id, a.model, a.provider_routing)] = run_id
        started = time.monotonic()
        with (out / f"{run_id}.rounds.jsonl").open("w", encoding="utf-8") as log:

            async def checkpoint(state) -> None:
                log.write(state.rounds[-1].model_dump_json() + "\n")
                log.flush()

            state = await DebateOrchestrator(router, agents, config, debate_id=run_id).run(
                on_round=checkpoint
            )
        states[run_id] = state
        (out / f"{run_id}.json").write_text(
            debate_to_json(state, compute_metrics(state)), encoding="utf-8"
        )
        # Le suffixe d'ancrage distingue les conditions dans les synthèses.
        models = sorted({pm.identifiant + suffix for pm in assignment})
        slugs = sorted({pm.slug for pm in assignment})
        run_meta[run_id] = {
            "modele": models[0] if len(models) == 1 else "mixte (" + ", ".join(slugs) + ")",
            "affectation": {str(i): pm.identifiant + suffix for i, pm in enumerate(assignment, start=1)},
            "duree_s": round(time.monotonic() - started, 1),
        }
        missing = sum(len(rs.failures) for rs in state.rounds)
        print(
            f"  [{run_id}] {state.current_round} tours, {missing} réponses manquantes, {run_meta[run_id]['duree_s']} s"
        )

    homogeneous = {k: v for k, v in runs.items() if k != "mixte"}
    print(
        f"Runs homogènes ({len(homogeneous)}) en parallèle, {len(citizens)} citoyens, {args.tours} tours :"
    )
    await asyncio.gather(*(one_run(k, v) for k, v in homogeneous.items()))
    if "mixte" in runs:
        print("Run mixte :")
        await one_run("mixte", runs["mixte"])

    rows: list[dict] = []
    summaries, finals = {}, {}
    for run_id, state in states.items():
        run_rows = response_rows(run_id, run_meta[run_id]["modele"], state, citizens_by_agent)
        rows += run_rows
        summaries[run_id] = summarize_run(run_rows)
        if run_id != "mixte":
            last = max(r["tour"] for r in run_rows)
            finals[run_id] = {
                r["citoyen_id"]: r["vote"]
                for r in run_rows
                if r["tour"] == last and r["statut"] == "ok"
            }
    for run_id in run_meta:
        cost = sum(v["cout_usd"] for k, v in router.by_run.items() if k.startswith(f"{run_id}|"))
        run_meta[run_id]["cout_usd"] = round(cost, 6)
        run_meta[run_id]["usage"] = {
            k.split("|", 1)[1]: dict(v)
            for k, v in router.by_run.items()
            if k.startswith(f"{run_id}|")
        }
        run_meta[run_id]["servi_par"] = {
            k.split("|", 1)[1]: dict(v)
            for k, v in router.served_by.items()
            if k.startswith(f"{run_id}|")
        }
    with (out / "reponses.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["run_id"])
        writer.writeheader()
        writer.writerows(rows)
    agreement = model_agreement(finals)
    population_manifest = args.population / "manifest.json"
    meta = {
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "mode": "hors_ligne" if args.hors_ligne else "appels_reels",
        "sujet": args.sujet,
        "question": config.question,
        "population": str(args.population.relative_to(ROOT)) if args.population.is_relative_to(ROOT) else str(args.population),
        "population_manifest_sha256": hashlib.sha256(population_manifest.read_bytes()).hexdigest()
        if population_manifest.exists() else None,
        "n_citoyens": len(citizens),
        "graine": args.graine,
        "tours": args.tours,
        "mode_vote": args.mode_vote,
        "temperature": args.temperature,
        "style_profil": args.style,
        "ancrage": args.ancrage,
        "opinions_domaines": args.opinions_domaines if args.ancrage.count("+") else None,
        "prompt_version": PROMPT_VERSION,
        "prompt_sha256": prompt_template_sha256(),
        "config": config.model_dump(mode="json"),
        "panel_nom": args.panel,
        "panel": [pm.model_dump() | {"identifiant": pm.identifiant, "nom": pm.slug} for pm in full_panel],
        "indisponibles": unavailable,
        "exclus": list(args.exclure),
        "runs": run_meta,
        "cout_total_usd": round(router.cost_usd, 6),
        "appels": router.calls,
        "jetons": {"entree": router.input_tokens, "sortie": router.output_tokens},
        "code_commit": _git_commit(),
    }  # fmt: skip
    (out / "manifest.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (out / "resume.json").write_text(
        json.dumps({"runs": summaries, "accord": agreement}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    (out / "rapport.md").write_text(render_report(meta, summaries, agreement), encoding="utf-8")
    print(
        f"\n{router.calls} appels, {router.input_tokens} + {router.output_tokens} jetons, ~{router.cost_usd:.4f} $"
    )
    print(f"Résultats -> {out}")
    return out


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--population", type=Path, default=DEFAULT_POPULATION)
    p.add_argument("--citoyens", type=int, default=24)
    p.add_argument("--tours", type=int, default=3)
    p.add_argument("--sujet", default="L1")
    p.add_argument("--graine", type=int, default=7)
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--mode-vote", choices=["secret", "public"], default="secret")
    p.add_argument("--style", choices=["recit", "fiche"], default="recit")
    p.add_argument(
        "--ancrage", default="aucun",
        choices=["aucun", "vote2022", "vote2022+stats", "vote2022+opinions"],
        help="ajouter au profil un vote au 1er tour 2022 (config/ancrage_politique.yaml), "
        "puis les opinions de cet électorat : parts (+stats) ou opinions tirées (+opinions), "
        "voir config/attitudes.yaml",
    )
    p.add_argument(
        "--opinions-domaines", choices=["tous", "autres"], default="tous",
        help="« autres » : retirer les questions du même domaine que la mesure",
    )
    p.add_argument("--sans-mixte", dest="mixte", action="store_false")
    p.add_argument("--budget-usd", type=float, default=5.0)
    p.add_argument(
        "--voisins", type=int, default=None,
        help="nombre d'autres citoyens dont chacun lit l'avis (défaut : tous)",
    )  # fmt: skip
    p.add_argument("--panel", default="defaut", help="nom du panel dans config/panels.yaml")
    p.add_argument("--panels", type=Path, default=PANELS, help=argparse.SUPPRESS)
    p.add_argument(
        "--modeles", nargs="*", default=[], help="ne garder que ces noms de modèles du panel"
    )
    p.add_argument(
        "--concurrence", type=int, default=4, help="appels simultanés par fournisseur"
    )
    p.add_argument(
        "--exclure", action="append", default=[],
        help="fournisseur ou nom de modèle à écarter (ex. gemini)",
    )  # fmt: skip
    p.add_argument("--hors-ligne", action="store_true", help="routeur simulé, aucun appel payant")
    p.add_argument("--sortie", type=Path, default=ROOT / "runs" / "pilote_citoyens")
    return p.parse_args(argv)


def main() -> None:
    asyncio.run(run_pilot(parse_args()))


if __name__ == "__main__":
    main()
