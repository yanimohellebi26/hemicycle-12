"""Pilote « exposition » : lire des articles avant de voter déplace-t-il le vote ?

Hors ligne (gratuit) : python -m scripts.run_exposure_pilot --hors-ligne
Réel (payant)        : python -m scripts.run_exposure_pilot --sujet L3 --modeles qwen3-235b

Plan (QUESTIONS_DE_RECHERCHE.md, Q8 et Q17 ; BRAINSTORM_RECHERCHE_IA.md, axe U) :
- les mêmes citoyens que le pilote « société » (foyers entiers, même graine) ;
- chacun vote une fois par condition, sans débat : ``temoin`` (aucun article), ``pour``,
  ``contre`` et ``neutre`` (articles de config/jeu_articles.yaml, selon leur direction par
  rapport à la mesure) ; ``mixte`` et ``mixte_inverse`` : moitié pour, moitié contre, en
  alternance, en commençant par l'un ou par l'autre (effet de l'ordre) ;
- les articles (média, titre, chapô) sont ajoutés au profil : « Ces derniers jours, j'ai lu
  ces articles ». Aucune consigne de s'en servir ;
- ``--reference <passes société>`` compare aussi au tour 0 déjà joué par les mêmes citoyens :
  pour le témoin, cet écart donne l'aléa entre deux tirages identiques.

Sorties dans runs/pilote_exposition/<horodatage>/ : manifest.json, citoyens.json,
<modele>__<condition>.json, reponses.csv, resume.json, rapport.md.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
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
from scripts.run_society_pilot import DEFAULT_POPULATION, read_rounds
from src.analytics import compute_metrics
from src.analytics.citizen_pilot import profile_groups, response_rows
from src.analytics.export import debate_to_json
from src.analytics.exposure import clean_lead, summarize_condition
from src.config_loader import build_debate_config
from src.models.debate import DebateState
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
from src.population.network import select_households
from src.scraping.curated import ARTICLE_SET_PATH, load_article_set, materialize
from src.scraping.media import STORE_DIR

CONDITIONS = ("temoin", "pour", "contre", "neutre", "mixte", "mixte_inverse")
# Régimes mixtes : moitié « pour », moitié « contre » (les premiers articles de chaque
# direction, donc les mêmes que dans les conditions pures), en alternance. « mixte » commence
# par un article « pour », « mixte_inverse » par un « contre » : l'écart entre les deux mesure
# l'effet de l'ordre de lecture (question 2).
MIXED = {"mixte": ("pour", "contre"), "mixte_inverse": ("contre", "pour")}
DEFAULT_CONDITIONS = ("temoin", "pour", "contre", "neutre")
INTRO = "Ces derniers jours, j'ai lu ces articles dans la presse :"


def article_block(articles: list[dict]) -> str:
    """Texte ajouté au profil : un article par ligne (média, titre, chapô)."""
    lines = [INTRO]
    for a in articles:
        lead = clean_lead(a.get("chapo", ""))
        lines.append(f"- {a['media_nom']} : « {a['titre']} »" + (f" {lead}" if lead else ""))
    return "\n".join(lines)


def pick_articles(full: dict, topic: str, conditions: list[str], count: int) -> dict[str, list]:
    """Les ``count`` premiers articles de chaque direction, dans l'ordre du fichier.

    Conditions mixtes : les ``count // 2`` premiers « pour » et « contre », en alternance.
    """
    if topic not in full["exposition"]:
        raise SystemExit(f"aucun article d'exposition pour {topic} dans le jeu")
    picked: dict[str, list] = {}
    for cond in conditions:
        if cond == "temoin":
            picked[cond] = []
            continue
        if cond in MIXED:
            if count % 2:
                raise SystemExit(f"« {cond} » : nombre d'articles pair attendu, {count} demandés")
            first, second = (
                [a for a in full["exposition"][topic] if a["sens"] == sens][: count // 2]
                for sens in MIXED[cond]
            )
            if len(first) < count // 2 or len(second) < count // 2:
                raise SystemExit(f"{topic}, « {cond} » : pas assez d'articles pour et contre")
            picked[cond] = [a for pair in zip(first, second, strict=True) for a in pair]
            continue
        arts = [a for a in full["exposition"][topic] if a["sens"] == cond][:count]
        if len(arts) < count:
            raise SystemExit(f"{topic}, « {cond} » : {len(arts)} article(s), {count} demandés")
        picked[cond] = arts
    return picked


def _pct(x: float | None) -> str:
    return "—" if x is None else f"{100 * x:.0f} %"


def _shift_cells(s: dict | None) -> list[str]:
    if not s or not s.get("comparables"):
        return ["—", "—", "—"]
    return [
        f"{s['changements']}/{s['comparables']} "
        f"({s['vers_pour']} / {s['vers_contre']} / {s['vers_abstention']})",
        f"{100 * s['ecart_pour']:+.0f} pts",
        f"{s['ecart_score']:+.2f} [{s['ic95'][0]:+.2f} ; {s['ic95'][1]:+.2f}]",
    ]


def render_report(meta: dict, summaries: dict[str, dict[str, dict]]) -> str:
    lines = [
        "# Pilote « exposition » : lire des articles déplace-t-il le vote ?",
        "",
        f"- Date : {meta['date']}",
        f"- Mesure : {meta['sujet']} — {meta['question']}",
        f"- Citoyens : {meta['n_citoyens']} électeurs dans {meta['n_foyers']} foyers, "
        f"graine {meta['graine']} ; ancrage : {meta['ancrage']}",
        f"- Conditions : {', '.join(meta['conditions'])} ; {meta['articles_par_condition']} "
        "articles par condition ; un vote par citoyen et par condition, sans débat",
        f"- Coût : {meta['cout_total_usd']:.4f} $ ({meta['appels']} appels)",
        "",
        "Lecture. Changements : citoyens dont le vote diffère de celui du témoin (vers pour /",
        "contre / abstention). Écart de « pour » : part des « pour » parmi tous les citoyens,",
        "condition moins témoin. Score : de -1 (contre, conviction 10) à +1 (pour, conviction",
        "10) ; intervalle par rééchantillonnage des foyers, qui ne couvre pas l'aléa d'un tirage",
        "à l'autre. La ligne « temoin » comparée au tour 0 déjà joué donne cet aléa.",
        "",
        "## Votes et écarts au témoin",
        "",
        "| Modèle | Condition | Pour / Contre / Abst. | Pour (exprimés) | Changements "
        "(vers pour / contre / abst.) | Écart de « pour » | Écart de score [IC 95 %] "
        "| Nomme un média lu |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for model, by_cond in summaries.items():
        for cond, s in by_cond.items():
            v = s["votes"]
            lines.append(
                f"| {model} | {cond} | {v['pour']} / {v['contre']} / {v['abstention']} "
                f"| {_pct(v['part_pour_exprimes'])} | "
                + " | ".join(_shift_cells(s["vs_temoin"]))
                + f" | {_pct(s['cite_un_media'])} |"
            )
    if any(s["vs_reference"] for by_cond in summaries.values() for s in by_cond.values()):
        lines += [
            "",
            "## Écarts au tour 0 déjà joué",
            "",
            "Mêmes citoyens, même consigne sans article, tirage de "
            + ", ".join(meta["reference"]) + ".",
            "",
            "| Modèle | Condition | Changements (vers pour / contre / abst.) "
            "| Écart de « pour » | Écart de score [IC 95 %] |",
            "|---|---|---|---|---|",
        ]
        for model, by_cond in summaries.items():
            for cond, s in by_cond.items():
                lines.append(f"| {model} | {cond} | " + " | ".join(_shift_cells(s["vs_reference"])) + " |")
    lines += ["", "## Articles lus", ""]
    for cond, arts in meta["articles"].items():
        if arts:
            lines.append(f"- **{cond}** : " + " ; ".join(f"{a['media_nom']}, « {a['titre']} »" for a in arts))
    if meta.get("indisponibles"):
        lines += ["", "## Modèles écartés au contrôle préalable", ""]
        lines += [f"- {m} : {err}" for m, err in meta["indisponibles"].items()]
    return "\n".join(lines) + "\n"


def reference_state(folders: list[Path], slug: str, citizens, config) -> DebateState | None:
    """Tour 0 déjà joué par les mêmes citoyens dans une passe du pilote « société »."""
    for folder in folders:
        paths = sorted(folder.glob(f"{slug}__*.rounds.jsonl"))
        if not paths:
            continue
        saved = json.loads((folder / "citoyens.json").read_text(encoding="utf-8"))
        if [c["citoyen_id"] for c in saved] != [c.citizen_id for c in citizens]:
            raise SystemExit(f"{folder.name} : pas les mêmes citoyens")
        return DebateState(
            debate_id=f"{slug}__reference", config=config, rounds=tuple(read_rounds(paths[0])[:1])
        )
    return None


async def run_pilot(args: argparse.Namespace, router=None) -> Path:
    population = load_population(args.population)
    by_id = {c.citizen_id: c for c in population}
    citizens = select_households(
        population, args.citoyens, args.graine, min_voters=args.min_electeurs
    )
    anchors, complements, _, suffix = anchoring(args, citizens, by_id)
    full = materialize(load_article_set(args.jeu), args.collecte)
    articles = pick_articles(full, args.sujet, args.conditions, args.articles)
    config = build_debate_config(
        args.sujet,
        max_rounds=1,
        convergence_threshold=len(citizens),
        stop_on_convergence=False,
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

    stamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    out = args.sortie / (stamp + ("_hors_ligne" if args.hors_ligne else ""))
    print(f"Contrôle des modèles ({'hors ligne' if args.hors_ligne else 'appels réels'}) :")
    candidates = [
        pm for pm in load_panel(args.panels, args.panel)
        if not args.modeles or pm.slug in args.modeles
    ]  # fmt: skip
    if not candidates:
        raise SystemExit("aucun modèle retenu dans le panel")
    panel, unavailable = await health_check(router, candidates, offline=args.hors_ligne)
    if not panel:
        raise SystemExit("aucun modèle disponible")
    out.mkdir(parents=True, exist_ok=False)

    citizens_by_agent = dict(enumerate(citizens, start=1))
    household_of = {i: c.menage_id for i, c in citizens_by_agent.items()}
    (out / "citoyens.json").write_text(json.dumps([
        {"agent_id": i, "citoyen_id": c.citizen_id, "menage_id": c.menage_id,
         "repere": short_label(c), **profile_groups(c),
         **({"vote_2022": anchors[c.citizen_id]} if anchors else {})}
        for i, c in citizens_by_agent.items()
    ], ensure_ascii=False, indent=1), encoding="utf-8")  # fmt: skip
    blocks = {cond: article_block(arts) if arts else "" for cond, arts in articles.items()}

    states: dict[str, dict[str, DebateState]] = {}
    run_meta: dict[str, dict] = {}

    async def one_model(pm: PanelModel) -> None:
        started = time.monotonic()
        for cond in args.conditions:
            if router.cost_usd > args.budget_usd:
                print(f"  [{pm.slug}__{cond}] sauté : budget de {args.budget_usd} $ atteint")
                continue
            profile_extra = {
                c.citizen_id: "\n".join(x for x in (complements.get(c.citizen_id), blocks[cond]) if x)
                for c in citizens
            }
            agents = citizen_agents(
                citizens, by_id, [pm] * len(citizens), style=args.style, complements=profile_extra
            )
            for a in agents:
                router.run_of_agent[(a.agent_id, a.model, a.provider_routing)] = pm.slug
            run_id = f"{pm.slug}__{cond}"
            state = await DebateOrchestrator(router, agents, config, debate_id=run_id).run()
            states.setdefault(pm.slug, {})[cond] = state
            (out / f"{run_id}.json").write_text(
                debate_to_json(state, compute_metrics(state)), encoding="utf-8"
            )
            missing = sum(len(rs.failures) for rs in state.rounds)
            print(f"  [{run_id}] {missing} réponses manquantes, ~{router.cost_usd:.3f} $")
        run_meta[pm.slug] = {
            "modele": pm.identifiant + suffix,
            "duree_s": round(time.monotonic() - started, 1),
        }

    print(
        f"{len(panel)} modèle(s), {len(citizens)} citoyens, conditions : "
        f"{', '.join(args.conditions)}"
    )
    await asyncio.gather(*(one_model(pm) for pm in panel))

    rows: list[dict] = []
    summaries: dict[str, dict[str, dict]] = {}
    for slug, by_cond in states.items():
        reference = reference_state(args.reference, slug, citizens, config)
        for cond, state in by_cond.items():
            for row in response_rows(
                f"{slug}__{cond}", run_meta[slug]["modele"], state, citizens_by_agent
            ):
                rows.append(row | {"condition": cond, "menage_id": household_of[row["agent_id"]]})
            summaries.setdefault(slug, {})[cond] = summarize_condition(
                state,
                by_cond.get("temoin") if cond != "temoin" else None,
                reference,
                household_of,
                sorted({a["media_nom"] for a in articles[cond]}),
                seed=args.graine,
            )
    for slug, m in run_meta.items():
        usage = {k.split("|", 1)[1]: dict(v) for k, v in router.by_run.items()
                 if k.startswith(f"{slug}|")}  # fmt: skip
        m["cout_usd"] = round(sum(u["cout_usd"] for u in usage.values()), 6)
        m["usage"] = usage
    with (out / "reponses.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["run_id"])
        writer.writeheader()
        writer.writerows(rows)
    meta = {
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "mode": "hors_ligne" if args.hors_ligne else "appels_reels",
        "sujet": args.sujet,
        "question": config.question,
        "n_citoyens": len(citizens),
        "n_foyers": len(set(household_of.values())),
        "min_electeurs_par_foyer": args.min_electeurs,
        "graine": args.graine,
        "conditions": list(args.conditions),
        "articles_par_condition": args.articles,
        "articles": {
            cond: [
                {k: a[k] for k in ("article", "media", "media_nom", "titre", "sens", "portee")}
                for a in arts
            ]
            for cond, arts in articles.items()
        },
        "texte_ajoute_au_profil": blocks,
        "reference": [p.name for p in args.reference],
        "temperature": args.temperature,
        "style_profil": args.style,
        "ancrage": args.ancrage,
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
    }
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
    p.add_argument("--min-electeurs", type=int, default=2)
    p.add_argument("--sujet", default="L3")
    p.add_argument("--conditions", nargs="+", choices=CONDITIONS, default=list(DEFAULT_CONDITIONS))
    p.add_argument("--articles", type=int, default=4, help="articles lus par condition")
    p.add_argument("--jeu", type=Path, default=ARTICLE_SET_PATH)
    p.add_argument("--collecte", type=Path, default=STORE_DIR / "articles.jsonl")
    p.add_argument(
        "--reference", nargs="*", type=Path, default=[],
        help="passes du pilote société : tour 0 déjà joué par les mêmes citoyens",
    )  # fmt: skip
    p.add_argument("--graine", type=int, default=7)
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--style", choices=["recit", "fiche"], default="recit")
    p.add_argument(
        "--ancrage", default="aucun",
        choices=["aucun", "vote2022", "vote2022+stats", "vote2022+opinions"],
    )  # fmt: skip
    p.add_argument("--opinions-domaines", choices=["tous", "autres"], default="tous")
    p.add_argument("--budget-usd", type=float, default=0.3)
    p.add_argument("--panel", default="elargi", help="nom du panel dans config/panels.yaml")
    p.add_argument("--panels", type=Path, default=PANELS, help=argparse.SUPPRESS)
    p.add_argument("--modeles", nargs="*", default=[], help="noms des modèles du panel à garder")
    p.add_argument("--concurrence", type=int, default=8, help="appels simultanés par fournisseur")
    p.add_argument("--hors-ligne", action="store_true", help="routeur simulé, aucun appel payant")
    p.add_argument("--sortie", type=Path, default=ROOT / "runs" / "pilote_exposition")
    args = p.parse_args(argv)
    if "temoin" not in args.conditions:
        p.error("la condition temoin est nécessaire : les autres lui sont comparées")
    return args


def main() -> None:
    asyncio.run(run_pilot(parse_args()))


if __name__ == "__main__":
    main()
