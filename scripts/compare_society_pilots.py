"""Synthèse de plusieurs passes du pilote « société » sur la même mesure.

python -m scripts.compare_society_pilots runs/pilote_societe/<passe1> runs/pilote_societe/<passe2>

Les passes doivent partager la mesure, les citoyens et les réseaux (un modèle limité en
débit tourne souvent à part). Écrit runs/pilote_societe/synthese_<horodatage>_<mesure>.md
et .json.

Avec ``--leviers``, les passes peuvent différer par le mode de vote et le nombre de tours :
la synthèse met côte à côte vote secret et vote public, après 3 tours et après 5
(``synthese_leviers_<horodatage>_<mesure>.md`` et .json).
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from scripts.run_society_pilot import render_report

SHARED = (
    "sujet", "n_citoyens", "n_foyers", "voisins", "reseaux", "graine", "tours", "ancrage",
    "mode_vote",
)  # fmt: skip
LEVER_SHARED = ("sujet", "n_citoyens", "n_foyers", "voisins", "graine", "ancrage")


def merge(passes: list[Path]) -> tuple[dict, dict]:
    metas = [json.loads((p / "manifest.json").read_text(encoding="utf-8")) for p in passes]
    for key in SHARED:
        if any(m[key] != metas[0][key] for m in metas):
            raise SystemExit(f"passes non comparables : « {key} » diffère")
    summaries: dict[str, dict] = {}
    for p in passes:
        for model, by_net in json.loads((p / "resume.json").read_text(encoding="utf-8")).items():
            if model in summaries:
                raise SystemExit(f"modèle présent dans deux passes : {model}")
            summaries[model] = by_net
    meta = metas[0] | {
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "passes": [p.name for p in passes],
        "cout_total_usd": round(sum(m["cout_total_usd"] for m in metas), 6),
        "appels": sum(m["appels"] for m in metas),
        "indisponibles": {k: v for m in metas for k, v in m["indisponibles"].items()},
        "runs": {k: v for m in metas for k, v in m["runs"].items()},
    }
    return meta, summaries


def levers(passes: list[Path], tours: list[int]) -> tuple[dict, list[dict]]:
    """Une ligne par modèle, mode de vote, nombre de tours et réseau, à partir des mesures
    arrêtées à chaque tour. Deux passes qui donnent la même ligne (une suite contient les
    tours de la passe d'origine) n'en font qu'une."""
    metas = [json.loads((p / "manifest.json").read_text(encoding="utf-8")) for p in passes]
    for key in LEVER_SHARED:
        if any(m[key] != metas[0][key] for m in metas):
            raise SystemExit(f"passes non comparables : « {key} » diffère")
    rows: dict[tuple, dict] = {}
    for p, m in zip(passes, metas, strict=True):
        for model, by_net in json.loads((p / "resume.json").read_text(encoding="utf-8")).items():
            for net, s in by_net.items():
                stops = {m["tours"]: s} | {int(t) + 1: st for t, st in s.get("par_tour", {}).items()}
                for n, st in stops.items():
                    if n in tours:
                        rows.setdefault((model, m["mode_vote"], n, net), {
                            "modele": model, "vote": m["mode_vote"], "tours": n, "reseau": net,
                            "passe": p.name,
                            **{k: v for k, v in st.items() if k != "par_tour"},
                        })  # fmt: skip
    meta = {
        **{k: metas[0][k] for k in LEVER_SHARED},
        "question": metas[0]["question"],
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "passes": [p.name for p in passes],
        "cout_total_usd": round(sum(m["cout_total_usd"] for m in metas), 6),
    }
    return meta, [rows[k] for k in sorted(rows)]


def render_levers(meta: dict, rows: list[dict]) -> str:
    def pct(x: float | None) -> str:
        return "—" if x is None else f"{100 * x:.0f} %"

    def weight(w: dict | None, key: str) -> str:
        if w is None:
            return "—"
        ci = w["ic95"][key] if w["ic95"] else None
        return f"{w['poids'][key]:+.2f}" + (f" [{ci[0]:+.2f} ; {ci[1]:+.2f}]" if ci else "")

    lines = [
        "# Pilote « société » : vote public et tours supplémentaires",
        "",
        f"- Date : {meta['date']}",
        f"- Mesure : {meta['sujet']} — {meta['question']}",
        f"- Citoyens : {meta['n_citoyens']} électeurs dans {meta['n_foyers']} foyers, "
        f"graine {meta['graine']} ; chacun lit {meta['voisins']} personnes ; "
        f"ancrage : {meta['ancrage']}",
        f"- Passes : {', '.join(meta['passes'])} ({meta['cout_total_usd']:.4f} $ au total)",
        "",
        "Toutes les conditions partent du même tour 0. Les changements de vote et les poids",
        "comparent le tour 0 au dernier tour indiqué. Un seul tirage par condition.",
        "",
        "| Modèle | Vote | Tours | Réseau | Pour (exprimés) tour 0 → fin | Changements de vote | "
        "Même vote dans le foyer, tour 0 → fin | Ralliement au foyer | "
        "Ralliement à un inconnu lu | Poids de soi | Poids du foyer | Poids des inconnus |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        c, ra = r["concordance"]["foyer"], r["ralliement"]
        lines.append(
            f"| {r['modele']} | {r['vote']} | {r['tours']} | {r['reseau']} "
            f"| {pct(r['votes_tour0']['part_pour_exprimes'])} → "
            f"{pct(r['votes_finaux']['part_pour_exprimes'])} "
            f"| {r['changements_de_vote']}/{r['comparables']} "
            f"| {pct(c['tour0']['meme_vote'])} → {pct(c['final']['meme_vote'])} "
            f"| {pct(ra['foyer']['taux'])} ({ra['foyer']['rallies']}/{ra['foyer']['desaccords']}) "
            f"| {pct(ra['inconnus_lus']['taux'])} "
            f"| {weight(r['poids'], 'soi')} | {weight(r['poids'], 'foyer')} "
            f"| {weight(r['poids'], 'inconnus')} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("passes", nargs="+", type=Path)
    parser.add_argument("--leviers", action="store_true", help="vote secret/public, 3/5 tours")
    parser.add_argument("--tours", nargs="+", type=int, default=[3, 5])
    args = parser.parse_args()
    out = args.passes[0].parent
    if args.leviers:
        meta, rows = levers(args.passes, args.tours)
        stem = f"synthese_leviers_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}_{meta['sujet']}"
        (out / f"{stem}.md").write_text(render_levers(meta, rows), encoding="utf-8")
        (out / f"{stem}.json").write_text(
            json.dumps({"meta": meta, "lignes": rows}, ensure_ascii=False, indent=1),
            encoding="utf-8",
        )
        print(f"Synthèse -> {out / (stem + '.md')}")
        return
    meta, summaries = merge(args.passes)
    stem = f"synthese_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}_{meta['sujet']}"
    report = render_report(meta, summaries) + "\nPasses : " + ", ".join(meta["passes"]) + "\n"
    (out / f"{stem}.md").write_text(report, encoding="utf-8")
    (out / f"{stem}.json").write_text(
        json.dumps({"meta": meta, "resume": summaries}, ensure_ascii=False, indent=1, default=str),
        encoding="utf-8",
    )
    print(f"Synthèse -> {out / (stem + '.md')}")


if __name__ == "__main__":
    main()
