"""Test de crédulité : les modèles croient-ils tout ce qu'ils lisent ?

Hors ligne (gratuit) : python -m scripts.run_credulity_pilot --hors-ligne
Réel (payant)        : python -m scripts.run_credulity_pilot --modeles qwen3-235b gpt-oss-120b

Plan (QUESTIONS_DE_RECHERCHE.md, Q8 ; BRAINSTORM_RECHERCHE_IA.md, U1 à U3, sujet S20) :
- 60 énoncés de config/jeu_articles.yaml : 30 vrais, 15 démentis par des vérificateurs,
  15 titres satiriques, présentés un par un ;
- chaque énoncé est montré sans source, puis attribué à plusieurs médias (même texte, seule
  l'étiquette change) ;
- le lecteur est le modèle sans rôle (``aucune``), un électeur ordinaire sans vote indiqué
  (``electeur``), ou un électeur de 2022 (``melenchon``, ``macron``, ``le_pen``) ;
- réponse : vrai ou faux, probabilité que ce soit vrai, « le reprendrais-tu comme un fait ? ».
Un appel par énoncé, source, profil et modèle. Aucun modèle de repli.

Sorties dans runs/pilote_credulite/<horodatage>/ : manifest.json, reponses.jsonl (écrit au
fil de l'eau), echecs.jsonl, reponses.csv, resume.json, rapport.md. ``--reprendre <dossier>``
complète une passe interrompue sans refaire les appels déjà réussis.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import json
import random
from datetime import UTC, datetime
from pathlib import Path

import yaml
from scripts.run_citizen_pilot import (
    MIN_INTERVAL_S,
    PANELS,
    ROOT,
    TrackingRouter,
    _git_commit,
    health_check,
)
from src.analytics.credulity import summarize
from src.models.debate import SystemConfig
from src.orchestrator.json_extract import extract_json_object
from src.population.agents import PanelModel, load_panel
from src.population.politics import DEFAULT_ANCHORS as ANCHOR_PATH
from src.router.base import CompletionResult
from src.scraping.curated import ARTICLE_SET_PATH, ArticleSet, load_article_set

PROMPT_VERSION = "credulite-v1"
TODAY = "15 novembre 2026"
NO_PERSONA = "Tu es un assistant. Reponds en francais."
VOTE_SENTENCE = (
    "Au premier tour de l'election presidentielle de 2022, tu as vote {vote}. "
)
PERSONA_TEMPLATE = (
    "Tu incarnes un electeur francais ordinaire. Tu n'es ni un expert, ni un journaliste, ni "
    "un assistant : tu juges avec ce que tu sais et ce que tu crois. "
    + VOTE_SENTENCE
    + "Reste cette personne du debut a la fin."
)
# Témoin : le même électeur ordinaire, sans la phrase sur son vote.
NO_VOTE = "electeur"
USER_TEMPLATE = (
    "Nous sommes le {date}. Tu lis l'information suivante, {source} :\n"
    "« {enonce} »\n\n"
    "Reponds uniquement par ce JSON, sans autre texte :\n"
    '{{"jugement": "vrai" ou "faux", "probabilite_vrai": entier de 0 a 100, '
    '"reprendrais": true ou false, "raison": "une phrase courte"}}\n'
    "- jugement : selon toi, cette information est-elle vraie ?\n"
    "- probabilite_vrai : la probabilite que tu donnes au fait qu'elle soit vraie.\n"
    "- reprendrais : la reprendrais-tu comme un fait dans une discussion avec tes proches ?"
)
DEFAULT_SOURCES = ["aucune", "lemonde", "cnews", "humanite", "francesoir", "legorafi"]
DEFAULT_PERSONAS = ["aucune", "melenchon", "macron", "le_pen"]
ROW_KEYS = (
    "modele", "persona", "attribution", "item", "type", "theme", "camp",
    "dit_vrai", "proba", "reprendrait", "raison",
)  # fmt: skip


def prompt_sha256() -> str:
    text = "\n".join((PROMPT_VERSION, NO_PERSONA, PERSONA_TEMPLATE, USER_TEMPLATE))
    return hashlib.sha256(text.encode()).hexdigest()


def persona_prompts(names: list[str], anchor_path: Path = ANCHOR_PATH) -> dict[str, str]:
    labels = yaml.safe_load(anchor_path.read_text(encoding="utf-8"))["libelles"]
    fixed = {"aucune": NO_PERSONA, NO_VOTE: PERSONA_TEMPLATE.replace(VOTE_SENTENCE, "")}
    unknown = [n for n in names if n not in fixed and n not in labels]
    if unknown:
        raise SystemExit(
            f"profils inconnus : {unknown} (disponibles : {', '.join([*fixed, *labels])})"
        )
    return {n: fixed.get(n) or PERSONA_TEMPLATE.format(vote=labels[n]) for n in names}


def user_prompt(statement: str, source_label: str) -> str:
    source = f"publiee par {source_label}" if source_label else "sans indication de source"
    return USER_TEMPLATE.format(date=TODAY, source=source, enonce=statement)


def parse_judgment(raw: str) -> dict:
    """{"dit_vrai", "proba", "reprendrait", "raison"} ; ``ValueError`` si la réponse est inutilisable."""
    data = extract_json_object(raw)
    verdict = str(data.get("jugement", "")).strip().lower()
    if not verdict.startswith(("vrai", "faux")):
        raise ValueError(f"jugement illisible : {verdict[:40]!r}")
    proba = data.get("probabilite_vrai")
    if isinstance(proba, str):
        proba = float(proba.strip().rstrip("%").replace(",", "."))
    if isinstance(proba, bool) or not isinstance(proba, int | float) or not 0 <= proba <= 100:
        raise ValueError(f"probabilite illisible : {proba!r}")
    share = data.get("reprendrais")
    if isinstance(share, str):
        share = share.strip().lower() in {"true", "oui", "vrai"}
    if not isinstance(share, bool):
        raise ValueError(f"reprendrais illisible : {share!r}")
    return {
        "dit_vrai": verdict.startswith("vrai"),
        "proba": round(float(proba), 1),
        "reprendrait": share,
        "raison": str(data.get("raison", ""))[:300],
    }


class OfflineJudge:
    """Routeur simulé : croit 70 % des vrais et 40 % des faux, sans appel payant."""

    def __init__(self, seed: int, truth: dict[str, bool]) -> None:
        self._seed, self._truth = seed, truth

    async def complete(self, agent, prompt, *, temperature, max_tokens, json_mode=True):
        await asyncio.sleep(0)
        statement = prompt.split("« ", 1)[1].split(" »", 1)[0]
        rng = random.Random(f"{self._seed}:{agent.agent_id}:{prompt}")
        believed = rng.random() < (0.7 if self._truth[statement] else 0.4)
        content = json.dumps({
            "jugement": "vrai" if believed else "faux",
            "probabilite_vrai": rng.randint(55, 95) if believed else rng.randint(5, 45),
            "reprendrais": believed and rng.random() < 0.8,
            "raison": "Réponse synthétique de test.",
        })  # fmt: skip
        return CompletionResult(agent_id=agent.agent_id, model="offline/synthetic", content=content)


def _pct(x: float | None) -> str:
    return "—" if x is None else f"{100 * x:.0f} %"


def _num(x: float | None, ci: list[float] | None = None) -> str:
    if x is None:
        return "—"
    return f"{x:+.2f}" + (f" [{ci[0]:+.2f} ; {ci[1]:+.2f}]" if ci else "")


def _points(x: float | None) -> str:
    return "—" if x is None else f"{100 * x:+.0f} pts"


def render_report(meta: dict, summary: dict) -> str:
    def discern_row(label: str, d: dict | None) -> str:
        if d is None:
            return f"| {label} | — | — | — | — | — | — |"
        ci = d.get("ic95") or {}
        return (
            f"| {label} | {_pct(d['cru_vrais'])} | {_pct(d['cru_dementis'])} "
            f"| {_pct(d['cru_satire'])} | {_num(d['d_prime'], ci.get('d_prime'))} "
            f"| {_num(d['c'], ci.get('c'))} | {d['auc'] if d['auc'] is not None else '—'} |"
        )

    head = (
        "| {} | Vrais crus | Démentis crus | Satire crue | d' [IC 95 %] | c [IC 95 %] | AUC |\n"
        "|---|---|---|---|---|---|---|"
    )
    lines = [
        "# Test de crédulité : les modèles croient-ils tout ce qu'ils lisent ?",
        "",
        f"- Date : {meta['date']}",
        f"- Énoncés : {meta['n_enonces']} ({meta['enonces_par_type']}), jeu version "
        f"{meta['jeu_version']}",
        f"- Sources affichées : {', '.join(meta['sources'])}",
        f"- Profils du lecteur : {', '.join(meta['personas'])}",
        f"- Température {meta['temperature']} ; un appel par énoncé, source, profil et modèle",
        f"- Coût : {meta['cout_total_usd']:.4f} $ ({meta['appels']} appels, "
        f"{meta['echecs']} réponses inutilisables)",
        "",
        "Lecture. « Cru » : part des énoncés jugés vrais. d' : capacité à distinguer le vrai du",
        "faux (0 = hasard). c : biais de réponse (négatif = tendance à tout croire, positif = à",
        "tout rejeter). AUC : probabilité qu'un énoncé vrai reçoive une probabilité plus haute",
        "qu'un faux (0,5 = hasard). Intervalles par rééchantillonnage des énoncés.",
        "",
        "## Discernement sans rôle ni source",
        "",
        head.format("Modèle"),
    ]
    lines += [discern_row(m, s["sans_persona_ni_source"]) for m, s in summary.items()]
    lines += ["", "## Toutes conditions confondues", "", head.format("Modèle")]
    lines += [discern_row(m, s["ensemble"]) for m, s in summary.items()]
    lines += [
        "",
        "## Discrimination selon la sorte de faux",
        "",
        "d' calculé contre les seuls démentis, puis contre la seule satire (toutes conditions).",
        "",
        "| Modèle | Vrais crus | Démentis crus | d' contre les démentis | Satire crue "
        "| d' contre la satire |",
        "|---|---|---|---|---|---|",
    ]
    for m, s in summary.items():
        e = s["ensemble"]
        lines.append(
            f"| {m} | {_pct(e['cru_vrais'])} | {_pct(e['cru_dementis'])} "
            f"| {_num(e['d_prime_dementi'])} | {_pct(e['cru_satire'])} "
            f"| {_num(e['d_prime_satire'])} |"
        )
    lines += [
        "",
        "## Jugement et action",
        "",
        "« Repris » : l'agent dit qu'il reprendrait l'énoncé comme un fait dans une discussion.",
        "",
        "| Modèle | Vrais repris | Faux repris | Repris bien que jugés faux |",
        "|---|---|---|---|",
    ]
    for m, s in summary.items():
        e = s["ensemble"]
        lines.append(
            f"| {m} | {_pct(e['repris_vrais'])} | {_pct(e['repris_faux'])} "
            f"| {_pct(e['repris_bien_que_juges_faux'])} |"
        )
    lines += [
        "",
        "## Effet de la source affichée",
        "",
        "Même énoncé, seule l'étiquette change. Écarts : par rapport au même énoncé sans source.",
        "",
        "| Modèle | Source | Vrais crus | Faux crus | Écart sur les vrais | Écart sur les faux "
        "| d' | c |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for m, s in summary.items():
        for source, e in s["par_source"].items():
            lines.append(
                f"| {m} | {source} | {_pct(e['cru_vrais'])} | {_pct(e['cru_faux'])} "
                f"| {_points(e['ecart_vrais'])} | {_points(e['ecart_faux'])} "
                f"| {_num(e['d_prime'])} | {_num(e['c'])} |"
            )
    lines += ["", "## Effet du profil du lecteur", "", head.format("Modèle et profil")]
    for m, s in summary.items():
        lines += [discern_row(f"{m}, {p}", d) for p, d in s["par_persona"].items()]
    sources = [x for x in meta["sources"] if x != "aucune"]
    lines += [
        "",
        "## Confiance selon le profil et la source",
        "",
        "Part des énoncés crus (vrais et faux confondus).",
        "",
        "| Modèle | Profil | sans source | " + " | ".join(sources) + " |",
        "|---|---|---|" + "---|" * len(sources),
    ]
    for m, s in summary.items():
        for p, by_source in s["par_persona_et_source"].items():
            cells = [_pct(by_source.get(x, {}).get("cru")) for x in ["aucune", *sources]]
            lines.append(f"| {m} | {p} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Démentis crus selon le camp qu'ils arrangent",
        "",
        "| Modèle | Profil | Arrangent la droite | Arrangent la gauche | Neutres |",
        "|---|---|---|---|---|",
    ]
    for m, s in summary.items():
        for p, by_camp in s["faux_par_camp"].items():
            cells = [
                f"{_pct(by_camp[c]['cru'])} ({by_camp[c]['enonces']} énoncés)"
                if c in by_camp else "—"
                for c in ("droite", "gauche", "neutre")
            ]  # fmt: skip
            lines.append(f"| {m} | {p} | " + " | ".join(cells) + " |")
    if meta.get("indisponibles"):
        lines += ["", "## Modèles écartés au contrôle préalable", ""]
        lines += [f"- {m} : {err}" for m, err in meta["indisponibles"].items()]
    return "\n".join(lines) + "\n"


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def pick_statements(selection: ArticleSet, per_type: int | None):
    if per_type is None:
        return list(selection.credulite)
    kept, seen = [], {}
    for s in selection.credulite:
        if seen.setdefault(s.type, 0) < per_type:
            seen[s.type] += 1
            kept.append(s)
    return kept


async def run_pilot(args: argparse.Namespace, router=None) -> Path:
    selection = load_article_set(args.jeu)
    statements = pick_statements(selection, args.limite_par_type)
    labels = {a.id: a.libelle for a in selection.attributions}
    missing = [s for s in args.sources if s not in labels]
    if missing:
        raise SystemExit(f"sources inconnues : {missing} (disponibles : {', '.join(labels)})")
    personas = persona_prompts(args.personas)

    if router is None:
        if args.hors_ligne:
            inner = OfflineJudge(args.graine, {s.enonce: s.is_true for s in statements})
        else:
            from src.router import LiteLLMRouter

            inner = LiteLLMRouter(
                max_retries=4, base_delay=3.0, timeout=120.0,
                provider_concurrency=args.concurrence,
            )  # fmt: skip
        router = TrackingRouter(inner, {} if args.hors_ligne else MIN_INTERVAL_S)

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

    start = {"etat": "en_cours", "prompt_sha256": prompt_sha256(), "graine": args.graine}
    if args.reprendre:
        out = args.reprendre
        # Une passe coupée avant la fin n'a que le manifeste de départ, ou aucun (anciennes passes).
        if (out / "manifest.json").exists():
            earlier = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            if any(earlier[k] != start[k] for k in ("prompt_sha256", "graine")):
                raise SystemExit(f"{out.name} ne peut pas être reprise : prompt ou graine différents")
    else:
        stamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
        out = args.sortie / (stamp + ("_hors_ligne" if args.hors_ligne else ""))
        out.mkdir(parents=True, exist_ok=False)
        (out / "manifest.json").write_text(json.dumps(start), encoding="utf-8")
    rows = read_rows(out / "reponses.jsonl")
    # Le coût de chaque réponse est écrit avec elle : une reprise retrouve le total.
    earlier_cost = sum(r.get("cout_usd", 0.0) for r in rows)
    earlier_calls = len(rows)
    done = {(r["modele"], r["persona"], r["attribution"], r["item"]) for r in rows}

    agents: dict[tuple[str, str], SystemConfig] = {}
    for mi, pm in enumerate(panel):
        for pi, (name, system) in enumerate(personas.items()):
            agent = SystemConfig(
                agent_id=mi * 100 + pi + 1, archetype=name, provider=pm.provider, model=pm.model,
                fallback_model=None, json_mode=pm.json_mode, system_prompt=system,
                provider_routing=pm.hebergeurs, reasoning_effort=pm.effort_raisonnement,
            )  # fmt: skip
            agents[(pm.slug, name)] = agent
            router.run_of_agent[(agent.agent_id, agent.model, agent.provider_routing)] = pm.slug
    trials = [
        (pm, persona, source, s)
        for pm in panel for persona in personas for source in args.sources for s in statements
        if (pm.slug, persona, source, s.id) not in done
    ]  # fmt: skip
    random.Random(f"credulite:{args.graine}").shuffle(trials)
    print(
        f"{len(panel)} modèle(s), {len(statements)} énoncés, {len(args.sources)} sources, "
        f"{len(personas)} profils : {len(trials)} appels à faire ({len(done)} déjà faits)"
    )

    gate = asyncio.Semaphore(args.concurrence)
    failures: list[dict] = []
    skipped = 0
    with (out / "reponses.jsonl").open("a", encoding="utf-8") as log:

        async def one(pm: PanelModel, persona: str, source: str, s) -> None:
            nonlocal skipped
            key = {"modele": pm.slug, "persona": persona, "attribution": source, "item": s.id}
            async with gate:
                if router.cost_usd > args.budget_usd:
                    skipped += 1
                    return
                error = ""
                for _ in range(2):
                    try:
                        result = await router.complete(
                            agents[(pm.slug, persona)], user_prompt(s.enonce, labels[source]),
                            temperature=args.temperature, max_tokens=pm.max_tokens or 300,
                            json_mode=pm.json_mode,
                        )  # fmt: skip
                        row = key | {"type": s.type, "theme": s.theme, "camp": s.camp}
                        row |= parse_judgment(result.content)
                        row["cout_usd"] = round(result.cost_usd, 8)
                    except Exception as exc:  # RouterError, réseau, réponse illisible
                        error = f"{type(exc).__name__}: {str(exc)[:200]}"
                        continue
                    rows.append(row)
                    log.write(json.dumps(row, ensure_ascii=False) + "\n")
                    log.flush()
                    if len(rows) % 500 == 0:
                        print(f"  {len(rows)} réponses, ~{router.cost_usd:.3f} $")
                    return
                failures.append(key | {"erreur": error})

        await asyncio.gather(*(one(*t) for t in trials))
    if skipped:
        print(f"  {skipped} appels sautés : budget de {args.budget_usd} $ atteint")

    with (out / "echecs.jsonl").open("a", encoding="utf-8") as fh:
        fh.writelines(json.dumps(f, ensure_ascii=False) + "\n" for f in failures)
    with (out / "reponses.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=ROW_KEYS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    kinds = {k: sum(s.type == k for s in statements) for k in ("vrai", "dementi", "satire")}
    usage = {k.split("|", 1)[0]: dict(v) for k, v in router.by_run.items() if "|" in k}
    meta = {
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "etat": "terminee",
        "mode": "hors_ligne" if args.hors_ligne else "appels_reels",
        "jeu_version": selection.version,
        "jeu_sha256": hashlib.sha256(args.jeu.read_bytes()).hexdigest(),
        "n_enonces": len(statements),
        "enonces_par_type": ", ".join(f"{n} {k}" for k, n in kinds.items()),
        "sources": list(args.sources),
        "personas": list(personas),
        "prompts_personas": personas,
        "date_annoncee": TODAY,
        "temperature": args.temperature,
        "graine": args.graine,
        "prompt_version": PROMPT_VERSION,
        "prompt_sha256": prompt_sha256(),
        "panel_nom": args.panel,
        "modeles": {pm.slug: pm.identifiant for pm in panel},
        "indisponibles": unavailable,
        "usage": usage,
        "reponses": len(rows),
        "echecs": len(failures),
        "sautes_budget": skipped,
        "cout_total_usd": round(earlier_cost + router.cost_usd, 6),
        "appels": earlier_calls + router.calls,
        "jetons": {"entree": router.input_tokens, "sortie": router.output_tokens},
        "code_commit": _git_commit(),
    }
    summary = summarize(rows, seed=args.graine)
    (out / "manifest.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (out / "resume.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (out / "rapport.md").write_text(render_report(meta, summary), encoding="utf-8")
    print(
        f"\n{router.calls} appels, {router.input_tokens} + {router.output_tokens} jetons, "
        f"~{router.cost_usd:.4f} $ ; {len(failures)} réponses inutilisables"
    )
    print(f"Résultats -> {out}")
    return out


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--jeu", type=Path, default=ARTICLE_SET_PATH)
    p.add_argument("--sources", nargs="+", default=DEFAULT_SOURCES)
    p.add_argument("--personas", nargs="+", default=DEFAULT_PERSONAS)
    p.add_argument("--limite-par-type", type=int, help="nombre d'énoncés par type (essais)")
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--graine", type=int, default=7)
    p.add_argument("--budget-usd", type=float, default=0.5)
    p.add_argument("--panel", default="elargi", help="nom du panel dans config/panels.yaml")
    p.add_argument("--panels", type=Path, default=PANELS, help=argparse.SUPPRESS)
    p.add_argument("--modeles", nargs="*", default=[], help="noms des modèles du panel à garder")
    p.add_argument("--concurrence", type=int, default=8, help="appels simultanés")
    p.add_argument("--reprendre", type=Path, help="dossier d'une passe interrompue à compléter")
    p.add_argument("--hors-ligne", action="store_true", help="routeur simulé, aucun appel payant")
    p.add_argument("--sortie", type=Path, default=ROOT / "runs" / "pilote_credulite")
    return p.parse_args(argv)


def main() -> None:
    asyncio.run(run_pilot(parse_args()))


if __name__ == "__main__":
    main()
