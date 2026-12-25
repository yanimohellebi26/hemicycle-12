"""Rejoue la même séance plusieurs fois, sans rien changer, et mesure ce qui varie.

    # Configuration A : un seul modèle, sans document (36 appels par séance, environ 0,013 $)
    uv run python -m scripts.repeat_session --modele openrouter/qwen/qwen3-235b-a22b-2507 \
        --hebergeur deepinfra --plafond-usd 0.20
    # Configuration C : douze modèles et corpus sourcé (36 appels par séance, environ 0,15 $)
    uv run python -m scripts.repeat_session --rag --plafond-usd 0.80
    # Synthèse des séances déjà jouées, sans appel de modèle
    uv run python -m scripts.repeat_session --synthese

Chaque séance complète est écrite dans ``runs/variabilite/<sujet>/`` et compte dans la
synthèse, quel que soit son vote. Une seule exclusion, fixée avant les passes : si un modèle
de repli a répondu, la séance n'a plus « les mêmes modèles » ; elle est gardée, signalée dans
la synthèse, et rejouée (deux fois au plus). ``--plafond-usd`` empêche de commencer une
séance de plus une fois la somme atteinte.

La synthèse (``docs/variabilite_L1.json``) ne garde que les votes, les convictions, les
modèles et les coûts : c'est elle que lisent le README et la page des mesures.
"""

from __future__ import annotations

import argparse
import asyncio
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from scripts.record_demo import build_service, record

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs" / "variabilite"
# Séance C publiée le 22 décembre 2026 : mêmes modèles, mêmes documents, mêmes prompts et mêmes
# réglages que les séances C du 25 décembre. La troisième du 25 a perdu ses modèles OpenRouter
# (plafond de la clé atteint) ; celle du 22 complète donc les trois tirages.
# La séance A du 13 décembre est antérieure à des changements du code : elle n'est pas comptée.
EARLIER = {"L1": (ROOT / "frontend" / "seance-heterogene.json",)}
VOTES = ("pour", "contre", "abstention")
MAX_REPLAYS = 2


def summarise(session: dict, name: str) -> dict:
    """Votes, convictions, modèles et coût d'une séance, sans les textes."""
    rounds = [m["round"] for m in session["messages"] if m["type"] == "round"]
    responses = [r for rs in rounds for r in rs["responses"]]
    served = [r["served"] for r in responses if r.get("served")]
    return {
        "nom": name,
        "configuration": session["configuration"],
        "enregistre_le": session["enregistre_le"],
        "duree_s": session["duree_s"],
        "cout_usd": round(sum(s["cost_usd"] for s in served), 4),
        "modeles": sorted({s["model"] for s in served}),
        "replis": sorted({r["agent_id"] for r in responses if (r.get("served") or {}).get("used_fallback")}),
        "manquantes": [[rs["round_num"], f["agent_id"]] for rs in rounds for f in rs["failures"]],
        "tours": [
            {str(r["agent_id"]): [r["vote"], r["conviction_score"]] for r in rs["responses"]}
            for rs in rounds
        ],
    }


def tally(votes: dict) -> dict[str, int]:
    counts = Counter(v[0] for v in votes.values())
    return {v: counts[v] for v in VOTES}


def agreement(a: dict, b: dict) -> tuple[int, int]:
    """Commissaires au même vote, et commissaires qui ont voté dans les deux séances."""
    common = a.keys() & b.keys()
    return sum(a[i][0] == b[i][0] for i in common), len(common)


def compare(sessions: list[dict]) -> dict:
    """Ce qui varie entre des séances jouées à l'identique, au premier et au dernier tour."""
    out: dict = {"seances": len(sessions)}
    for label, index in (("premier_tour", 0), ("dernier_tour", -1)):
        finals = [s["tours"][index] for s in sessions]
        pairs = [agreement(a, b) for a, b in combinations(finals, 2)]
        agents = sorted({i for f in finals for i in f}, key=int)
        by_agent = {i: [f[i][0] if i in f else None for f in finals] for i in agents}
        out[label] = {
            "scrutins": [tally(f) for f in finals],
            "accord_par_paire": [list(p) for p in pairs],
            "accord_moyen": round(sum(s / n for s, n in pairs) / len(pairs), 4) if pairs else None,
            "commissaires_instables": [i for i, v in by_agent.items() if len({x for x in v if x}) > 1],
            "votes": by_agent,
        }
    return out


def collect(folder: Path) -> dict:
    """La synthèse de toutes les séances d'un dossier, par configuration."""
    paths = sorted(folder.glob("*.json"))
    if not paths:
        raise SystemExit(f"aucune séance dans {folder}")
    sessions = [summarise(json.loads(p.read_text()), p.stem) for p in [*EARLIER.get(folder.name, ()), *paths]]
    kept = [s for s in sessions if not s["replis"]]
    return {
        "sujet": folder.name,
        "cout_total_usd": round(sum(s["cout_usd"] for s in sessions), 4),
        "ecartees_pour_repli": [s["nom"] for s in sessions if s["replis"]],
        "configurations": {
            c: compare([s for s in kept if s["configuration"] == c])
            for c in sorted({s["configuration"] for s in kept})
        },
        "seances": sessions,
    }


async def repeat(folder: Path, args: argparse.Namespace) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    spent, done, replays = 0.0, 0, 0
    while done < args.fois:
        if spent >= args.plafond_usd:
            raise SystemExit(f"plafond atteint : {spent:.4f} $, {done} séance(s) sur {args.fois}")
        # Un service neuf à chaque fois : aucune mémoire d'une séance à l'autre.
        service = build_service(args.modele, tuple(args.hebergeur))
        session = await record(service, args.sujet, args.tours, rag=args.rag, timeout_s=args.attente_max)
        session = {"modele": args.modele, "hebergeurs": args.hebergeur, **session}
        config = session["configuration"]
        number = len(list(folder.glob(f"{config}-*.json"))) + 1
        path = folder / f"{config}-{number}.json"
        path.write_text(json.dumps(session, ensure_ascii=False, indent=1) + "\n")
        summary = summarise(session, path.stem)
        spent += summary["cout_usd"]
        print(
            f"{path.stem} : {tally(summary['tours'][-1])}, manquantes {summary['manquantes'] or 'aucune'}, "
            f"replis {summary['replis'] or 'aucun'}, {summary['duree_s']} s, {summary['cout_usd']} $",
            flush=True,
        )
        if summary["replis"]:
            replays += 1
            if replays > MAX_REPLAYS:
                raise SystemExit("trop de séances avec repli : vérifier scripts.smoke_router --tous")
        else:
            done += 1
    print(f"{done} séances, {spent:.4f} $")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sujet", default="L1", help="projet de loi (config/topics.yaml)")
    ap.add_argument("--fois", type=int, default=3)
    ap.add_argument("--tours", type=int, default=3)
    ap.add_argument("--modele", help="identifiant LiteLLM joué par les 12 commissaires")
    ap.add_argument("--hebergeur", action="append", default=[], help="OpenRouter : hébergeur imposé")
    ap.add_argument("--rag", action="store_true", help="donner les extraits de data/corpus")
    ap.add_argument("--attente-max", type=float, default=300, help="secondes au plus entre deux tours")
    ap.add_argument("--plafond-usd", type=float, default=0.80)
    ap.add_argument("--synthese", action="store_true", help="écrire la synthèse, sans appel de modèle")
    args = ap.parse_args()

    folder = RUNS / args.sujet
    if not args.synthese:
        asyncio.run(repeat(folder, args))
    data = collect(folder)
    out = ROOT / "docs" / f"variabilite_{args.sujet}.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    for name, c in data["configurations"].items():
        for label in ("premier_tour", "dernier_tour"):
            print(name, label, c[label]["scrutins"], "accord", c[label]["accord_moyen"],
                  "instables", c[label]["commissaires_instables"])  # fmt: skip
    print(f"{data['cout_total_usd']} $ en tout -> {out}")


if __name__ == "__main__":
    main()
