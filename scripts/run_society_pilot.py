"""Pilote « société » : des foyers entiers du recensement discutent d'une mesure.

Hors ligne (gratuit) : python -m scripts.run_society_pilot --hors-ligne
Réel (payant)        : python -m scripts.run_society_pilot --panel elargi --modeles qwen3-235b

Plan (questions 18 et 19 de QUESTIONS_DE_RECHERCHE.md) :
- N électeurs pris par foyers entiers (au moins 2 électeurs par foyer par défaut).
- Tour 0 joué une seule fois par modèle : chacun donne son avis sans rien lire.
- Puis le débat repart de ce tour 0 dans chaque réseau (src/population/network.py) :
  ``inconnus`` (on ne lit jamais son foyer), ``foyer_anonyme`` (on lit son foyer sans le
  savoir), ``foyer`` (on lit son foyer et le lien est écrit) ; sur demande, ``semblables``
  (on lit les inconnus qui nous ressemblent le plus).
- Mêmes citoyens, mêmes opinions initiales, même nombre de personnes lues : seul le réseau
  change. Aucun modèle de repli : une panne est une réponse manquante.

Leviers d'influence, sans rejouer ce qui existe déjà :
- ``--depuis <passe>`` reprend le tour 0 d'une passe précédente (mêmes citoyens, mêmes avis
  de départ) : on peut alors changer une seule chose, par exemple ``--mode-vote public`` ;
- ``--depuis <passe> --prolonger`` continue les débats de cette passe, réseau par réseau,
  jusqu'à ``--tours``.

Sorties dans runs/pilote_societe/<horodatage>/ : manifest.json, citoyens.json, reseaux.json,
<modele>__<reseau>.json et .rounds.jsonl, reponses.csv, resume.json, rapport.md.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path

from scripts.run_citizen_pilot import (
    MIN_INTERVAL_S,
    PANELS,
    ROOT,
    TrackingRouter,
    _git_commit,
    anchoring,
    health_check,
)
from src.analytics import compute_metrics
from src.analytics.citizen_pilot import profile_groups, response_rows
from src.analytics.export import debate_to_json
from src.analytics.society import by_round, summarize_condition
from src.config_loader import build_debate_config
from src.models.debate import RoundState, VoteMode
from src.orchestrator import DebateOrchestrator
from src.population.agents import (
    PROMPT_VERSION,
    PanelModel,
    citizen_agents,
    load_panel,
    load_population,
    prompt_template_sha256,
    short_label,
)
from src.population.network import (
    DEFAULT_MODES,
    MODES,
    household_pairs,
    select_households,
    social_network,
)
from src.population.render import render_recit

DEFAULT_POPULATION = ROOT / "data" / "population" / "france_2000m_g42"


def _pct(x: float | None) -> str:
    return "—" if x is None else f"{100 * x:.0f} %"


def render_report(meta: dict, summaries: dict[str, dict[str, dict]]) -> str:
    lines = [
        "# Pilote « société » : ce que le foyer change au vote",
        "",
        f"- Date : {meta['date']}",
        f"- Mesure : {meta['sujet']} — {meta['question']}",
        f"- Citoyens : {meta['n_citoyens']} électeurs dans {meta['n_foyers']} foyers "
        f"({meta['n_paires_foyer']} paires de personnes vivant ensemble), graine {meta['graine']}",
        f"- Chacun lit {meta['voisins']} personnes ; {meta['tours']} tours ; "
        f"vote {meta['mode_vote']} ; ancrage : {meta['ancrage']}",
        *(
            [
                f"- {'Suite des débats' if meta.get('prolonge') else 'Tour 0 repris'} de : "
                + ", ".join(meta["depuis"])
            ]
            if meta.get("depuis")
            else []
        ),
        f"- Coût : {meta['cout_total_usd']:.4f} $ ({meta['appels']} appels)",
        "",
        "Le tour 0 est commun aux réseaux d'un même modèle. Un seul tirage par condition :",
        "les chiffres décrivent ce pilote.",
        "",
        "## Votes et accord dans les foyers",
        "",
        "| Modèle | Réseau | Pour (exprimés) tour 0 → final | Changements de vote | "
        "Même vote dans le foyer, tour 0 → final | Même vote entre inconnus, tour 0 → final |",
        "|---|---|---|---|---|---|",
    ]
    for model, by_net in summaries.items():
        for net, s in by_net.items():
            c = s["concordance"]
            lines.append(
                f"| {model} | {net} | {_pct(s['votes_tour0']['part_pour_exprimes'])} → "
                f"{_pct(s['votes_finaux']['part_pour_exprimes'])} "
                f"| {s['changements_de_vote']}/{s['comparables']} "
                f"| {_pct(c['foyer']['tour0']['meme_vote'])} → {_pct(c['foyer']['final']['meme_vote'])} "
                f"| {_pct(c['inconnus']['tour0']['meme_vote'])} → {_pct(c['inconnus']['final']['meme_vote'])} |"
            )
    lines += [
        "",
        "## Qui rallie qui",
        "",
        "Ralliement : parmi les paires en désaccord au tour 0, part des personnes qui finissent",
        "sur le vote initial de l'autre. Poids : régression du score final (de -1 à +1) sur son",
        "score initial, la moyenne de son foyer et la moyenne des inconnus lus, avec un",
        "intervalle à 95 % (rééchantillonnage des foyers). Dans le réseau `inconnus`, le foyer",
        "n'est pas lu : sa ligne donne le niveau sans échange.",
        "",
        "| Modèle | Réseau | Ralliement au foyer | Ralliement à un inconnu lu | Poids de soi | "
        "Poids du foyer | Poids des inconnus | Réactions vers le foyer (attendu) |",
        "|---|---|---|---|---|---|---|---|",
    ]

    def weight(w: dict | None, key: str) -> str:
        if w is None:
            return "—"
        ci = w["ic95"][key] if w["ic95"] else None
        return f"{w['poids'][key]:+.2f}" + (f" [{ci[0]:+.2f} ; {ci[1]:+.2f}]" if ci else "")

    for model, by_net in summaries.items():
        for net, s in by_net.items():
            r, a = s["ralliement"], s["attention"]
            seen = f"{_pct(a['vers_le_foyer'])} ({_pct(a['attendu'])})" if s["foyer_lu"] else "—"
            lines.append(
                f"| {model} | {net} "
                f"| {_pct(r['foyer']['taux'])} ({r['foyer']['rallies']}/{r['foyer']['desaccords']}) "
                f"| {_pct(r['inconnus_lus']['taux'])} ({r['inconnus_lus']['rallies']}/{r['inconnus_lus']['desaccords']}) "
                f"| {weight(s['poids'], 'soi')} | {weight(s['poids'], 'foyer')} "
                f"| {weight(s['poids'], 'inconnus')} | {seen} |"
            )
    if any("par_tour" in s for by_net in summaries.values() for s in by_net.values()):
        lines += [
            "",
            "## Au fil des tours",
            "",
            "Les mêmes mesures, arrêtées après chaque tour d'échange (toujours comparées au tour 0).",
            "",
            "| Modèle | Réseau | Tour | Pour (exprimés) | Changements de vote | "
            "Même vote dans le foyer | Ralliement au foyer | Ralliement à un inconnu lu | "
            "Poids de soi | Poids du foyer | Poids des inconnus |",
            "|---|---|---|---|---|---|---|---|---|---|---|",
        ]
        for model, by_net in summaries.items():
            for net, s in by_net.items():
                for t, st in s.get("par_tour", {}).items():
                    r = st["ralliement"]
                    lines.append(
                        f"| {model} | {net} | {t} "
                        f"| {_pct(st['votes_finaux']['part_pour_exprimes'])} "
                        f"| {st['changements_de_vote']}/{st['comparables']} "
                        f"| {_pct(st['concordance']['foyer']['final']['meme_vote'])} "
                        f"| {_pct(r['foyer']['taux'])} | {_pct(r['inconnus_lus']['taux'])} "
                        f"| {weight(st['poids'], 'soi')} | {weight(st['poids'], 'foyer')} "
                        f"| {weight(st['poids'], 'inconnus')} |"
                    )
    if meta.get("indisponibles"):
        lines += ["", "## Modèles écartés au contrôle préalable", ""]
        lines += [f"- {m} : {err}" for m, err in meta["indisponibles"].items()]
    return "\n".join(lines) + "\n"


_SAME_AS_SOURCE = {
    "sujet": "sujet", "graine": "graine", "n_citoyens": "citoyens",
    "min_electeurs_par_foyer": "min_electeurs", "voisins": "voisins", "ancrage": "ancrage",
    "temperature": "temperature", "style_profil": "style",
}  # fmt: skip


def read_rounds(path: Path) -> list[RoundState]:
    with path.open(encoding="utf-8") as fh:
        return [RoundState.model_validate_json(line) for line in fh if line.strip()]


def check_source(source: Path, args: argparse.Namespace, citizens) -> None:
    """Une passe précédente n'est reprise que si elle porte sur les mêmes citoyens, la même
    mesure et le même prompt ; pour une suite, le mode de vote doit aussi être le même."""
    meta = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    differs = [k for k, a in _SAME_AS_SOURCE.items() if meta[k] != getattr(args, a)]
    if meta["mode"] != ("hors_ligne" if args.hors_ligne else "appels_reels"):
        differs.append("mode")
    if meta["prompt_sha256"] != prompt_template_sha256():
        differs.append("prompt_sha256")
    if args.prolonger and meta["mode_vote"] != args.mode_vote:
        differs.append("mode_vote")
    if args.prolonger and not set(args.reseaux) <= set(meta["reseaux"]):
        differs.append("reseaux")
    saved = json.loads((source / "citoyens.json").read_text(encoding="utf-8"))
    if [c["citoyen_id"] for c in saved] != [c.citizen_id for c in citizens]:
        differs.append("citoyens")
    if differs:
        raise SystemExit(f"{source.name} ne peut pas être reprise : diffère sur {differs}")


async def run_pilot(args: argparse.Namespace, router=None) -> Path:
    population = load_population(args.population)
    by_id = {c.citizen_id: c for c in population}
    citizens = select_households(
        population, args.citoyens, args.graine, min_voters=args.min_electeurs
    )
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

    for source in args.depuis:
        check_source(source, args, citizens)
    stamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    out = args.sortie / (stamp + ("_hors_ligne" if args.hors_ligne else ""))
    print(f"Contrôle des modèles ({'hors ligne' if args.hors_ligne else 'appels réels'}) :")
    full_panel = load_panel(args.panels, args.panel)
    candidates = [pm for pm in full_panel if not args.modeles or pm.slug in args.modeles]
    if not candidates:
        raise SystemExit("aucun modèle retenu dans le panel")
    panel, unavailable = await health_check(router, candidates, offline=args.hors_ligne)
    if not panel:
        raise SystemExit("aucun modèle disponible")
    out.mkdir(parents=True, exist_ok=False)

    citizens_by_agent = dict(enumerate(citizens, start=1))
    household_of = {i: c.menage_id for i, c in citizens_by_agent.items()}
    networks = {
        mode: social_network(citizens, args.voisins, args.graine, mode) for mode in args.reseaux
    }
    pairs = household_pairs(citizens)
    (out / "citoyens.json").write_text(json.dumps([
        {"agent_id": i, "citoyen_id": c.citizen_id, "menage_id": c.menage_id,
         "repere": short_label(c), **profile_groups(c), "recit": render_recit(c, by_id),
         **({"vote_2022": anchors[c.citizen_id], "ancrage": complements[c.citizen_id]}
            if anchors else {}),
         **({"opinions": opinions[c.citizen_id]} if opinions else {})}
        for i, c in citizens_by_agent.items()
    ], ensure_ascii=False, indent=1), encoding="utf-8")  # fmt: skip
    (out / "reseaux.json").write_text(json.dumps({
        "paires_foyer": [{"a": a, "b": b, "lien": rel} for a, b, rel in pairs],
        "reseaux": {
            mode: {str(a): {"lus": sorted(peers), "liens": labels.get(a, {})}
                   for a, peers in neighbors.items()}
            for mode, (neighbors, labels) in networks.items()
        },
    }, ensure_ascii=False, indent=1), encoding="utf-8")  # fmt: skip

    states: dict[str, dict[str, object]] = {}
    run_meta: dict[str, dict] = {}

    async def one_model(pm: PanelModel) -> None:
        agents = citizen_agents(
            citizens, by_id, [pm] * len(citizens), style=args.style, complements=complements
        )
        for a in agents:
            router.run_of_agent[(a.agent_id, a.model, a.provider_routing)] = pm.slug
        started = time.monotonic()
        source = next((d for d in args.depuis if any(d.glob(f"{pm.slug}__*.rounds.jsonl"))), None)
        if args.depuis and source is None:
            print(f"  [{pm.slug}] sauté : absent des passes reprises")
            return
        if source is not None:
            # Tour 0 d'une passe précédente : mêmes avis de départ, rien n'est rejoué.
            first = read_rounds(next(iter(sorted(source.glob(f"{pm.slug}__*.rounds.jsonl")))))
            start_rounds = first[:1]
        else:
            # Tour 0 : avis de départ, sans rien lire ; commun à tous les réseaux.
            start = await DebateOrchestrator(
                router, agents, config.model_copy(update={"max_rounds": 1}), debate_id=pm.slug
            ).run()
            start_rounds = list(start.rounds)

        async def one_network(mode: str) -> None:
            run_id = f"{pm.slug}__{mode}"
            neighbors, labels = networks[mode]
            initial = (
                read_rounds(source / f"{run_id}.rounds.jsonl") if args.prolonger else start_rounds
            )
            with (out / f"{run_id}.rounds.jsonl").open("w", encoding="utf-8") as log:
                for rs in initial:
                    log.write(rs.model_dump_json() + "\n")

                async def checkpoint(state) -> None:
                    log.write(state.rounds[-1].model_dump_json() + "\n")
                    log.flush()

                state = await DebateOrchestrator(
                    router, agents, config, debate_id=run_id,
                    neighbors=neighbors, peer_labels=labels,
                ).run(on_round=checkpoint, initial_rounds=initial)  # fmt: skip
            states.setdefault(pm.slug, {})[mode] = state
            (out / f"{run_id}.json").write_text(
                debate_to_json(state, compute_metrics(state)), encoding="utf-8"
            )
            missing = sum(len(rs.failures) for rs in state.rounds)
            print(f"  [{run_id}] {state.current_round} tours, {missing} réponses manquantes")

        # Les réseaux d'un même modèle se suivent : un seul débat à la fois par modèle.
        for mode in args.reseaux:
            if router.cost_usd > args.budget_usd:
                print(f"  [{pm.slug}__{mode}] sauté : budget de {args.budget_usd} $ atteint")
                continue
            await one_network(mode)
        run_meta[pm.slug] = {
            "modele": pm.identifiant + suffix,
            "duree_s": round(time.monotonic() - started, 1),
        }

    print(
        f"{len(panel)} modèle(s), {len(citizens)} citoyens dans "
        f"{len(set(household_of.values()))} foyers, réseaux : {', '.join(args.reseaux)}"
    )
    await asyncio.gather(*(one_model(pm) for pm in panel))

    rows: list[dict] = []
    summaries: dict[str, dict[str, dict]] = {}
    for slug, by_net in states.items():
        for mode, state in by_net.items():
            for row in response_rows(
                f"{slug}__{mode}", run_meta[slug]["modele"], state, citizens_by_agent
            ):
                rows.append(row | {"reseau": mode, "menage_id": household_of[row["agent_id"]]})
            summaries.setdefault(run_meta[slug]["modele"], {})[mode] = summarize_condition(
                state, household_of, networks[mode][0], seed=args.graine
            ) | {"par_tour": by_round(state, household_of, networks[mode][0], seed=args.graine)}
    for slug, m in run_meta.items():
        usage = {k.split("|", 1)[1]: dict(v) for k, v in router.by_run.items()
                 if k.startswith(f"{slug}|")}  # fmt: skip
        m["cout_usd"] = round(sum(u["cout_usd"] for u in usage.values()), 6)
        m["usage"] = usage
        m["servi_par"] = {k.split("|", 1)[1]: dict(v) for k, v in router.served_by.items()
                          if k.startswith(f"{slug}|")}  # fmt: skip
    with (out / "reponses.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["run_id"])
        writer.writeheader()
        writer.writerows(rows)
    population_manifest = args.population / "manifest.json"
    meta = {
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "mode": "hors_ligne" if args.hors_ligne else "appels_reels",
        "sujet": args.sujet,
        "question": config.question,
        "population": str(args.population.relative_to(ROOT))
        if args.population.is_relative_to(ROOT) else str(args.population),
        "population_manifest_sha256": hashlib.sha256(population_manifest.read_bytes()).hexdigest()
        if population_manifest.exists() else None,
        "n_citoyens": len(citizens),
        "n_foyers": len(set(household_of.values())),
        "n_paires_foyer": len(pairs),
        "min_electeurs_par_foyer": args.min_electeurs,
        "voisins": args.voisins,
        "reseaux": list(args.reseaux),
        "graine": args.graine,
        "tours": args.tours,
        "mode_vote": args.mode_vote,
        "depuis": [d.name for d in args.depuis],
        "prolonge": args.prolonger,
        "temperature": args.temperature,
        "style_profil": args.style,
        "ancrage": args.ancrage,
        "opinions_domaines": args.opinions_domaines if args.ancrage.count("+") else None,
        "prompt_version": PROMPT_VERSION,
        "prompt_sha256": prompt_template_sha256(),
        "config": config.model_dump(mode="json"),
        "panel_nom": args.panel,
        "indisponibles": unavailable,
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
        json.dumps(summaries, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (out / "rapport.md").write_text(render_report(meta, summaries), encoding="utf-8")
    print(
        f"\n{router.calls} appels, {router.input_tokens} + {router.output_tokens} jetons, "
        f"~{router.cost_usd:.4f} $"
    )
    print(f"Résultats -> {out}")
    return out


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--population", type=Path, default=DEFAULT_POPULATION)
    p.add_argument("--citoyens", type=int, default=100)
    p.add_argument(
        "--min-electeurs", type=int, default=2,
        help="nombre minimal d'électeurs par foyer (1 : inclut les personnes seules)",
    )  # fmt: skip
    p.add_argument("--voisins", type=int, default=8, help="nombre de personnes lues par citoyen")
    p.add_argument("--reseaux", nargs="+", choices=MODES, default=list(DEFAULT_MODES))
    p.add_argument("--tours", type=int, default=3)
    p.add_argument("--sujet", default="L3")
    p.add_argument("--graine", type=int, default=7)
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--mode-vote", choices=["secret", "public"], default="secret")
    p.add_argument("--style", choices=["recit", "fiche"], default="recit")
    p.add_argument(
        "--ancrage", default="aucun",
        choices=["aucun", "vote2022", "vote2022+stats", "vote2022+opinions"],
    )  # fmt: skip
    p.add_argument("--opinions-domaines", choices=["tous", "autres"], default="tous")
    p.add_argument("--budget-usd", type=float, default=2.0)
    p.add_argument("--panel", default="elargi", help="nom du panel dans config/panels.yaml")
    p.add_argument("--panels", type=Path, default=PANELS, help=argparse.SUPPRESS)
    p.add_argument("--modeles", nargs="*", default=[], help="noms des modèles du panel à garder")
    p.add_argument("--concurrence", type=int, default=8, help="appels simultanés par fournisseur")
    p.add_argument(
        "--depuis", nargs="*", type=Path, default=[],
        help="passes précédentes dont on reprend le tour 0 (mêmes citoyens, mêmes avis)",
    )  # fmt: skip
    p.add_argument(
        "--prolonger", action="store_true",
        help="avec --depuis : continuer les débats de ces passes au lieu de repartir du tour 0",
    )  # fmt: skip
    p.add_argument("--hors-ligne", action="store_true", help="routeur simulé, aucun appel payant")
    p.add_argument("--sortie", type=Path, default=ROOT / "runs" / "pilote_societe")
    args = p.parse_args(argv)
    if args.prolonger and not args.depuis:
        p.error("--prolonger demande --depuis")
    return args


def main() -> None:
    asyncio.run(run_pilot(parse_args()))


if __name__ == "__main__":
    main()
