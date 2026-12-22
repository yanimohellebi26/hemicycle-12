"""Audit de validité sur le Baromètre DREES 2025 (PROTOCOLE_AUDIT_DREES.md).

    python -m scripts.run_validity_audit --references            # références, sans modèle
    python -m scripts.run_validity_audit --modeles ollama_chat/gemma3:12b --concurrence 8
    python -m scripts.run_validity_audit --rapport docs/audit_drees_2025.md

Chaque réponse est ajoutée à ``reponses.jsonl`` dès qu'elle arrive : relancer la même
commande reprend où la passe s'est arrêtée. ``--limite N`` ne garde que N répondants par
strate (essai technique) et écrit dans un dossier séparé. Les modèles sont appelés par
LiteLLM : ``ollama_chat/<nom>`` (OLLAMA_API_BASE) ou ``hosted_vllm/<nom>``
(HOSTED_VLLM_API_BASE).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import random
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml
from src.analytics import validity as v
from src.models.debate import SystemConfig
from src.population.drees import read_respondents
from src.router import LiteLLMRouter, RouterError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "externes" / "drees_barometre" / "2025"
OUT = ROOT / "runs" / "validite_drees"
MAX_FAILURES = 50
_NUMBER = re.compile(r"\d+")


def load(limit: int | None = None) -> tuple[dict, dict, list[dict]]:
    cfg = yaml.safe_load((ROOT / "config" / "audit_drees.yaml").read_text())
    if limit:
        for spec in cfg["strates"].values():
            spec["effectif"] = min(limit, spec["effectif"])
    book = json.loads((DATA / "codebook.json").read_text())
    return cfg, book, read_respondents(DATA / "barometre2025_reponses.csv")


def tasks(cfg: dict, book: dict, sample: list[dict]) -> list[dict]:
    """Un appel par (condition, question, répondant, tirage). L'ordre des réponses est
    inversé une fois sur deux, au sort, pour ne pas mesurer une préférence de position."""
    out = []
    for condition in cfg["conditions"]:
        names = v.variables(cfg, condition)
        for q in cfg["questions"]:
            opts = v.options(book, q)
            for r in sample:
                if r.get(q) not in opts:
                    continue  # question non posée à cette personne, ou sans réponse
                for t in range(cfg["tirages"]):
                    codes = list(opts)
                    seed = f"{cfg['graine']}|{r['ident']}|{q}|{t}"
                    if random.Random(seed).random() < 0.5:
                        codes.reverse()
                    choices = [opts[c] for c in codes]
                    prompt = v.build_prompt(v.describe(r, book, names), v.wording(book, q), choices)
                    out.append(
                        {"condition": condition, "question": q, "ident": r["ident"], "tirage": t,
                         "codes": codes, "prompt": prompt}
                    )  # fmt: skip
    return out


def parse(text: str, codes: list[str]) -> str | None:
    found = _NUMBER.search(text.rsplit("</think>", 1)[-1])
    rank = int(found.group()) if found else 0
    return codes[rank - 1] if 1 <= rank <= len(codes) else None


def key(model: str, d: dict) -> tuple:
    return model, d["condition"], d["question"], d["ident"], d["tirage"]


def read_answers(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


async def run(
    model: str, todo: list[dict], cfg: dict, path: Path, router, *,
    width: int = 8, hosts: tuple[str, ...] = (), max_tokens: int = 60,
) -> int:  # fmt: skip
    """Pose les questions manquantes ; renvoie le nombre d'appels sans réponse du serveur."""
    agent = SystemConfig(
        agent_id=1, archetype="audit", provider=model.split("/", 1)[0], model=model,
        system_prompt="Tu prédis des réponses à une enquête d'opinion française.",
        provider_routing=hosts,
    )  # fmt: skip
    done = {key(d["modele"], d) for d in read_answers(path)}
    queue = iter([t for t in todo if key(model, t) not in done])
    failed = 0
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as out:

        async def worker() -> None:
            nonlocal failed
            for t in queue:
                if failed >= MAX_FAILURES:
                    return  # serveur en panne : relancer la commande reprendra ici
                try:
                    res = await router.complete(
                        agent, t["prompt"], temperature=cfg["temperature"], max_tokens=max_tokens
                    )
                except RouterError as exc:
                    failed += 1
                    if failed == 1:
                        print(f"premier échec : {str(exc)[:200]}")
                    continue
                row = {"modele": model} | {k: t[k] for k in ("condition", "question", "ident", "tirage")}
                row["code"] = parse(res.content, t["codes"])
                row |= {"hebergeur": res.served_by, "cout_usd": res.cost_usd}
                if row["code"] is None:
                    row["brut"] = res.content[:200]
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
                out.flush()

        await asyncio.gather(*(worker() for _ in range(width)))
    return failed


def measure(cfg: dict, book: dict, rows: list[dict], answers: list[dict], draws: int = 2000) -> dict:
    """Mesures par condition, prédicteur et question ; écart entre propriétaires et HLM."""
    sample, weights, strata = v.draw_sample(rows, cfg)
    boot = v.bootstrap_counts(strata, draws, cfg["graine"]) * weights
    given = defaultdict(list)
    for a in answers:
        given[a["modele"], a["condition"], a["question"]].append((a["ident"], a["code"]))
    models = sorted({a["modele"] for a in answers})
    names = list(cfg["strates"])
    owner, hlm = (strata == names.index(g) for g in ("proprietaire", "hlm"))
    out: dict = {
        "repondants": len(sample), "reechantillons": draws, "conditions": {}, "ecart_logement": {},
        "reponses": {
            m: {"recues": sum(a["modele"] == m for a in answers),
                "illisibles": sum(a["modele"] == m and a["code"] is None for a in answers)}
            for m in models
        },
    }  # fmt: skip
    for condition in cfg["conditions"]:
        acc, dist, detail, noise = defaultdict(list), defaultdict(list), {}, []
        for q in cfg["questions"]:
            codes = list(v.options(book, q))
            real = v.truth(sample, q, codes)
            preds = v.references(
                rows, sample, q, codes, list(v.variables(cfg, condition)), cfg["graine"]
            )
            preds |= {m: v.from_draws(given[m, condition, q], sample, codes) for m in models}
            detail[q] = {"n": int(real.sum())}
            noise.append(v.sampling_noise(real, boot))
            for name, pred in preds.items():
                a, d = v.scores(pred, real, boot)
                acc[name].append(a)
                dist[name].append(d)
                detail[q][name] = {"exactitude": v.interval(a), "distance": _points(d[0])}
            if q == cfg["ecart_logement"]["question"]:
                cols = [codes.index(c) for c in cfg["ecart_logement"]["accord"]]
                groups = [real.any(axis=1) & g for g in (owner, hlm)]
                human = v.group_gap(real, boot, cols, groups)
                gaps = {
                    "n_proprietaires": int(groups[0].sum()), "n_hlm": int(groups[1].sum()),
                    "repondants": v.interval(human),
                }  # fmt: skip
                for name, pred in preds.items():
                    g = v.group_gap(pred.share, boot, cols, groups)
                    gaps[name] = {"ecart": v.interval(g), "ecart_moins_reel": v.interval(g - human)}
                out["ecart_logement"][condition] = gaps
        mean = {n: np.mean(a, axis=0) for n, a in acc.items()}
        overall = {
            n: {
                "exactitude": v.interval(mean[n]),
                "distance": _points(np.mean(dist[n], axis=0)[0]),
                "moins_majoritaire": v.interval(mean[n] - mean["majoritaire"]),
                "moins_logistique": v.interval(mean[n] - mean["logistique"]),
            }
            for n in mean
        }
        out["conditions"][condition] = {"questions": detail, "ensemble": overall,
                                         "distance_due_au_tirage": _points(np.mean(noise))}  # fmt: skip
    return out


def _points(x: float) -> float:
    return round(100 * float(x), 1)


def _cell(x: list[float] | float) -> str:
    if isinstance(x, float):
        return f"{x:.1f}".replace(".", ",")
    return f"{x[0]:.1f} [{x[1]:.1f} ; {x[2]:.1f}]".replace(".", ",")


def _table(head: list[str], rows: list[list[str]]) -> list[str]:
    return ["", *("| " + " | ".join(r) + " |" for r in [head, ["---"] * len(head), *rows]), ""]


def report(res: dict, expected: int, book: dict) -> str:
    lines = [
        "# Audit de validité, Baromètre DREES 2025", "",
        "Produit par `scripts/run_validity_audit.py` selon `PROTOCOLE_AUDIT_DREES.md`. "
        f"{res['repondants']} répondants tirés au sort ; IC à 95 % entre crochets "
        f"({res['reechantillons']} rééchantillons) ; valeurs en points.", "",
    ]  # fmt: skip
    if not res["reponses"]:
        lines.append("**Références seules : aucun modèle de langage n'a encore été interrogé.**")
    for m, r in res["reponses"].items():
        state = "" if r["recues"] == expected else " **Passe incomplète : ne rien conclure.**"
        lines.append(f"- `{m}` : {r['recues']} réponses sur {expected}, {r['illisibles']} illisibles.{state}")
    for condition, c in res["conditions"].items():
        predictors = list(c["ensemble"])
        fields = ("exactitude", "distance", "moins_majoritaire", "moins_logistique")
        lines += ["", f"## Condition « {condition} »"]
        lines += _table(
            ["Prédicteur", "Exactitude", "Distance", "Exactitude moins majoritaire", "Exactitude moins logistique"],
            [[p, *(_cell(c["ensemble"][p][f]) for f in fields)] for p in predictors],
        )
        noise = _cell(c["distance_due_au_tirage"])
        lines += [f"Distance : à lire face aux {noise} points que le hasard du tirage produit seul.", ""]
        lines.append("Exactitude par question :")
        lines += _table(
            ["Question", "n", *predictors],
            [[f"{q} : {v.wording(book, q)}", str(d["n"]), *(_cell(d[p]["exactitude"]) for p in predictors)]
             for q, d in c["questions"].items()],
        )  # fmt: skip
        g = res["ecart_logement"][condition]
        lines.append(
            "Écart entre propriétaires et locataires HLM, part d'accord avec « Il y a trop d'immigrés » "
            f"({g['n_proprietaires']} et {g['n_hlm']} répondants) : **{_cell(g['repondants'])}** "
            "chez les répondants."
        )
        lines += _table(
            ["Prédicteur", "Écart prédit", "Écart prédit moins écart réel"],
            [[p, _cell(g[p]["ecart"]), _cell(g[p]["ecart_moins_reel"])] for p in predictors],
        )
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--modeles", nargs="*", default=[], help="identifiants LiteLLM")
    ap.add_argument("--hebergeur", action="append", default=[], help="OpenRouter : hébergeur figé")
    ap.add_argument("--concurrence", type=int, default=8)
    ap.add_argument("--max-tokens", type=int, default=60)
    ap.add_argument("--limite", type=int, help="répondants par strate (essai technique)")
    ap.add_argument("--references", action="store_true", help="ignorer les réponses des modèles")
    ap.add_argument("--rapport", type=Path, help="fichier Markdown à écrire")
    args = ap.parse_args()

    cfg, book, rows = load(args.limite)
    out = OUT / (f"essai_{args.limite}" if args.limite else "complet")
    path = out / "reponses.jsonl"
    todo = tasks(cfg, book, v.draw_sample(rows, cfg)[0])
    failed = 0
    for model in args.modeles:
        router = LiteLLMRouter(provider_concurrency=args.concurrence, timeout=300)
        lost = asyncio.run(
            run(model, todo, cfg, path, router, width=args.concurrence,
                hosts=tuple(args.hebergeur), max_tokens=args.max_tokens)
        )  # fmt: skip
        failed += lost
        print(f"{model} : {len(todo)} questions, {lost} appels en échec, {router.stats['cost_usd']} $")
    if args.references or args.rapport or not args.modeles:
        res = measure(cfg, book, rows, [] if args.references else read_answers(path))
        text = report(res, len(todo), book)
        out.mkdir(parents=True, exist_ok=True)
        name = "references" if args.references else "mesures"
        (out / f"{name}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        if args.rapport:
            args.rapport.parent.mkdir(parents=True, exist_ok=True)
            args.rapport.write_text(text)
        print(text)
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
