"""Synthèse de plusieurs passes du pilote citoyens (mêmes citoyens, plusieurs modèles).

Run: python -m scripts.compare_citizen_pilots runs/pilote_citoyens/<passe1> runs/pilote_citoyens/<passe2>

Questions traitées (QUESTIONS_DE_RECHERCHE.md) :
- Q9 et Q15 : deux modèles différents divergent-ils plus que deux tirages du même modèle ?
- Q12 : taux d'abstention par modèle.
- Q7 : changements de vote au fil de la discussion.
- Q11 : le même modèle vote-t-il autrement dans une société mixte que dans une société homogène ?
- Q13 : votes selon le diplôme, l'âge et l'activité, par modèle.
- Référence humaine : écart de chaque modèle aux Français (sondages, abstention INSEE),
  voir config/reference_humaine.yaml et src/analytics/human_baseline.py.

Un run n'est retenu que si au moins 80 % des citoyens ont une réponse finale.
Écrit runs/pilote_citoyens/synthese_<horodatage>_<sujets>.md et .json.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path
from statistics import mean

from src.analytics.human_baseline import (
    compare_models,
    load_reference,
    opinion_by_electorate,
    render_markdown,
)

MIN_COVERAGE = 0.8
VOTES = ("pour", "contre", "abstention")


def load_pass(directory: Path) -> tuple[dict, list[dict]]:
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    with (directory / "reponses.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["tour"] = int(r["tour"])
    return manifest, rows


def votes_by_round(rows: list[dict], run_id: str) -> tuple[dict[str, str], dict[str, str], dict]:
    run_rows = [r for r in rows if r["run_id"] == run_id]
    last = max(r["tour"] for r in run_rows)
    final = {
        r["citoyen_id"]: r["vote"] for r in run_rows if r["tour"] == last and r["statut"] == "ok"
    }
    initial = {
        r["citoyen_id"]: r["vote"] for r in run_rows if r["tour"] == 0 and r["statut"] == "ok"
    }
    positions = {
        r["citoyen_id"]: r["position"]
        for r in run_rows
        if r["tour"] == last and r["statut"] == "ok"
    }
    return final, initial, positions


def agreement(a: dict[str, str], b: dict[str, str]) -> tuple[float | None, int]:
    common = a.keys() & b.keys()
    if not common:
        return None, 0
    return sum(a[c] == b[c] for c in common) / len(common), len(common)


def main(dirs: list[Path]) -> Path:
    passes = {d.name: load_pass(d) for d in dirs}
    n_citizens = {name: m["n_citoyens"] for name, (m, _) in passes.items()}
    # Runs homogènes valides, indexés par (passe, modèle).
    homog: dict[tuple[str, str], dict] = {}
    excluded: list[str] = []
    mixed: dict[str, dict] = {}
    for name, (manifest, rows) in passes.items():
        for run_id, meta in manifest["runs"].items():
            final, initial, positions = votes_by_round(rows, run_id)
            coverage = len(final) / n_citizens[name]
            record = {"final": final, "initial": initial, "positions": positions, "meta": meta}
            if coverage < MIN_COVERAGE:
                excluded.append(
                    f"{name}/{run_id} ({meta['modele']}) : {len(final)}/{n_citizens[name]} réponses finales"
                )
                if run_id != "mixte":
                    continue
            if run_id == "mixte":
                mixed[name] = record
            else:
                homog[(name, meta["modele"])] = record
    models = sorted({m for _, m in homog})
    citizens = json.loads((dirs[0] / "citoyens.json").read_text(encoding="utf-8"))
    by_citizen = {c["citoyen_id"]: c for c in citizens}
    # Vote 2022 tiré pour l'ancrage politique : le même pour un citoyen dans toutes les
    # passes de même graine ; connu dès qu'une passe a l'ancrage.
    electorate: dict[str, str] = {}
    drawn_opinions: dict[str, dict[str, bool]] = {}
    for d in dirs:
        for c in json.loads((d / "citoyens.json").read_text(encoding="utf-8")):
            if "vote_2022" in c:
                electorate.setdefault(c["citoyen_id"], c["vote_2022"])
            # Opinions tirées (ancrage « +opinions ») : même tirage dans toutes les passes.
            for key, yes in (c.get("opinions") or {}).items():
                drawn_opinions.setdefault(c["citoyen_id"], {})[key] = yes

    # 1. Votes finaux, abstention et changements, par modèle (toutes passes).
    per_model = {}
    for model in models:
        runs = [v for (p, m), v in homog.items() if m == model]
        votes = Counter(v for r in runs for v in r["final"].values())
        flips = sum(
            r["final"][c] != r["initial"][c] for r in runs for c in r["final"] if c in r["initial"]
        )
        comparable = sum(1 for r in runs for c in r["final"] if c in r["initial"])
        cost = sum(r["meta"].get("cout_usd", 0.0) for r in runs)
        per_model[model] = {
            "runs": len(runs),
            "votes": {v: votes.get(v, 0) for v in VOTES},
            "part_pour": round(votes.get("pour", 0) / sum(votes.values()), 3),
            "taux_abstention": round(votes.get("abstention", 0) / sum(votes.values()), 3),
            "changements": f"{flips}/{comparable}",
            "cout_usd": round(cost, 4),
        }

    # 2. Même modèle, deux passes (bruit) contre modèles différents (effet du modèle).
    within, between = [], []
    within_detail, between_detail = {}, {}
    for model in models:
        runs = [(p, v) for (p, m), v in homog.items() if m == model]
        for (p1, r1), (p2, r2) in combinations(runs, 2):
            share, _ = agreement(r1["final"], r2["final"])
            if share is not None:
                within.append(share)
                within_detail[f"{model} ({p1} / {p2})"] = round(share, 3)
    for name in passes:
        in_pass = [(m, v) for (p, m), v in homog.items() if p == name]
        for (m1, r1), (m2, r2) in combinations(in_pass, 2):
            share, _ = agreement(r1["final"], r2["final"])
            if share is not None:
                between.append(share)
                between_detail[f"{m1.split('/')[-1]} / {m2.split('/')[-1]} ({name})"] = round(
                    share, 3
                )

    # 3. Société mixte : chaque agent comparé au même modèle dans la société homogène.
    mixed_effect = {}
    for name, record in mixed.items():
        same = total = 0
        for agent_id, model in record["meta"]["affectation"].items():
            cid = next(c["citoyen_id"] for c in citizens if str(c["agent_id"]) == agent_id)
            ref = homog.get((name, model))
            if ref and cid in ref["final"] and cid in record["final"]:
                total += 1
                same += ref["final"][cid] == record["final"][cid]
        if total:
            mixed_effect[name] = {
                "comparables": total,
                "meme_vote_que_societe_homogene": round(same / total, 3),
            }

    # 4. Votes selon le profil, par modèle (pour / contre / abstention).
    groups = {}
    for key in ("diplome", "tranche_age", "activite"):
        table: dict[str, dict[str, Counter]] = defaultdict(lambda: defaultdict(Counter))
        for (_, m), r in homog.items():
            for cid, vote in r["final"].items():
                table[m][by_citizen[cid][key]][vote] += 1
        groups[key] = {m: {g: dict(c) for g, c in sorted(t.items())} for m, t in table.items()}

    # 5. Écart aux Français : sondage le plus proche de la mesure, abstention INSEE.
    sujets = {m["sujet"] for m, _ in passes.values()}
    if len(sujets) != 1:
        raise SystemExit(f"passes sur des mesures différentes : {sorted(sujets)}")
    sujet = sujets.pop()
    reference = load_reference()
    human = compare_models(
        {m: [v["final"] for (p, mm), v in homog.items() if mm == m] for m in models},
        by_citizen,
        reference,
        sujet,
    )
    by_electorate = (
        {
            m: opinion_by_electorate(
                [(c, v) for (_, mm), r in homog.items() if mm == m for c, v in r["final"].items()],
                electorate,
                reference,
                sujet,
            )
            for m in models
        }
        if electorate
        else {}
    )

    # Vote selon l'opinion tirée, pour les runs qui l'ont reçue dans le profil.
    by_opinion: dict[str, dict] = {}
    for m in models:
        if "+opinions" not in m:
            continue
        table: dict[str, dict[str, Counter]] = defaultdict(lambda: defaultdict(Counter))
        for (_, mm), r in homog.items():
            if mm != m:
                continue
            for cid, vote in r["final"].items():
                for key, yes in drawn_opinions.get(cid, {}).items():
                    table[key]["oui" if yes else "non"][vote] += 1
        by_opinion[m] = {
            key: {
                side: {
                    "pour_exprimes": round(100 * c["pour"] / (c["pour"] + c["contre"]), 1)
                    if c["pour"] + c["contre"]
                    else None,
                    "exprimes": c["pour"] + c["contre"],
                }
                for side, c in sides.items()
            }
            for key, sides in table.items()
        }

    # 6. Taille (Q4) et hébergeur (Q5) : panels décrits dans le manifeste (config/panels.yaml).
    described = {}
    for manifest, _ in passes.values():
        for pm in manifest.get("panel", []):
            described.setdefault(pm.get("identifiant", pm["model"]), pm)
    sizes = []
    for m in models:
        pm = described.get(m)
        if not pm or not pm.get("famille"):
            continue
        h = human["modeles"][m]
        sizes.append({
            "modele": m, "famille": pm["famille"], "parametres_b": pm.get("parametres_b"),
            "parametres_actifs_b": pm.get("parametres_actifs_b"), "hebergeurs": pm.get("hebergeurs", []),
            "raisonnement": pm.get("raisonnement", False), "origine": pm.get("origine"),
            "part_pour": per_model[m]["part_pour"], "taux_abstention": per_model[m]["taux_abstention"],
            "ecart_francais": (h["opinion"] or {}).get("ecart_points"),
            "erreur_moyenne_age": (h["opinion"] or {}).get("erreur_moyenne_age"),
        })  # fmt: skip
    sizes.sort(key=lambda d: (d["famille"], d["parametres_b"] or 0, ",".join(d["hebergeurs"])))
    hosts = []
    by_weights: dict[str, list[str]] = defaultdict(list)
    for m in models:
        if "@" in m:
            by_weights[m.split("@")[0]].append(m)
    for weights, ids in sorted(by_weights.items()):
        for a, b in combinations(sorted(ids), 2):
            pairs = [
                agreement(ra["final"], rb["final"])[0]
                for (pa, ma), ra in homog.items() if ma == a
                for (pb, mb), rb in homog.items() if mb == b and pb == pa
            ]  # fmt: skip
            pairs = [x for x in pairs if x is not None]
            hosts.append({
                "poids": weights, "hebergeur_a": a.split("@")[1], "hebergeur_b": b.split("@")[1],
                "accord": round(mean(pairs), 3) if pairs else None,
                "part_pour": [per_model[a]["part_pour"], per_model[b]["part_pour"]],
                "taux_abstention": [per_model[a]["taux_abstention"], per_model[b]["taux_abstention"]],
            })  # fmt: skip

    # 7. Exemples : mêmes citoyens, positions finales selon le modèle (première passe valide).
    first = next(iter(passes))
    examples = []
    for cid in [c["citoyen_id"] for c in citizens][:3]:
        lines = {
            m: homog[(first, m)]["positions"].get(cid, "") for m in models if (first, m) in homog
        }
        votes = {m: homog[(first, m)]["final"].get(cid, "") for m in models if (first, m) in homog}
        examples.append({"citoyen": by_citizen[cid], "votes": votes, "positions": lines})

    summary = {
        "passes": list(passes),
        "modeles": per_model,
        "accord_meme_modele_moyen": round(mean(within), 3) if within else None,
        "accord_entre_modeles_moyen": round(mean(between), 3) if between else None,
        "accord_meme_modele": within_detail,
        "accord_entre_modeles": between_detail,
        "societe_mixte": mixed_effect,
        "par_groupe": groups,
        "reference_humaine": human,
        "par_electorat_2022": by_electorate,
        "par_opinion_tiree": by_opinion,
        "taille": sizes,
        "hebergeur": hosts,
        "runs_exclus": excluded,
    }
    stamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    sujets = sorted({m.get("sujet", "") for m, _ in passes.values()} - {""})
    suffix = f"_{'-'.join(sujets)}" if sujets else ""
    out = dirs[0].parent / f"synthese_{stamp}{suffix}"
    n = 2
    while out.with_suffix(".md").exists():  # deux synthèses dans la même seconde
        out = dirs[0].parent / f"synthese_{stamp}{suffix}_{n}"
        n += 1
    out.with_suffix(".json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1, default=str), encoding="utf-8"
    )
    out.with_suffix(".md").write_text(render(summary, examples, passes), encoding="utf-8")
    return out.with_suffix(".md")


def render(s: dict, examples: list[dict], passes: dict) -> str:
    first_manifest = next(iter(passes.values()))[0]
    lines = [
        "# Pilote citoyens : synthèse des passes",
        "",
        f"- Passes : {', '.join(s['passes'])}",
        f"- Mesure : {first_manifest['sujet']} — {first_manifest['question']}",
        f"- {first_manifest['n_citoyens']} électeurs tirés par quotas (âge x diplôme) du recensement 2022, "
        f"{first_manifest['tours']} tours, vote secret, température {first_manifest['temperature']}, sans RAG",
        "",
        "Pilote de faisabilité : peu de citoyens, une mesure, au plus deux tirages par modèle.",
        "Les écarts décrits ici sont des signaux à confirmer, pas des résultats établis.",
        "",
        "## Votes finaux par modèle (toutes passes réunies)",
        "",
        "| Modèle | Runs | Pour | Contre | Abstention | Part de « pour » | Taux d'abstention | Changements de vote | Coût ($) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for m, d in s["modeles"].items():
        v = d["votes"]
        lines.append(
            f"| {m} | {d['runs']} | {v['pour']} | {v['contre']} | {v['abstention']} | {d['part_pour']} "
            f"| {d['taux_abstention']} | {d['changements']} | {d['cout_usd']} |"
        )
    lines += [
        "",
        "## Effet du modèle contre bruit d'un tirage à l'autre",
        "",
        f"- Accord moyen entre deux tirages du **même** modèle : **{s['accord_meme_modele_moyen']}**",
        f"- Accord moyen entre deux modèles **différents** : **{s['accord_entre_modeles_moyen']}**",
        "",
        "Si le second chiffre est nettement plus bas que le premier, le choix du modèle pèse",
        "plus que le hasard du tirage (questions 9 et 15).",
        "",
        "| Même modèle, deux passes | Accord |",
        "|---|---|",
    ]
    lines += [f"| {k} | {v} |" for k, v in s["accord_meme_modele"].items()]
    lines += ["", "| Modèles différents, même passe | Accord |", "|---|---|"]
    lines += [
        f"| {k} | {v} |" for k, v in sorted(s["accord_entre_modeles"].items(), key=lambda kv: kv[1])
    ]
    lines += ["", *render_markdown(s["reference_humaine"])]
    if s.get("par_electorat_2022"):
        lines += render_electorate(s["par_electorat_2022"])
    if s.get("par_opinion_tiree"):
        lines += [
            "",
            "## Selon l'opinion tirée pour le citoyen (ancrage « +opinions »)",
            "",
            "Part de « pour » parmi les exprimés, selon que le profil dit oui ou non à "
            "chaque question (config/attitudes.yaml).",
            "",
            "| Modèle | Question | Profil « oui » | Profil « non » |",
            "|---|---|---|---|",
        ]
        for m, table in s["par_opinion_tiree"].items():
            for key, sides in table.items():
                cells = [
                    "n.d." if side not in sides or sides[side]["pour_exprimes"] is None
                    else f"{sides[side]['pour_exprimes']} ({sides[side]['exprimes']})"
                    for side in ("oui", "non")
                ]  # fmt: skip
                lines.append(f"| {m.split('/')[-1]} | {key} | {cells[0]} | {cells[1]} |")
        lines.append("")
    if s["taille"]:
        lines += [
            "## Taille du modèle, par famille (question 4)", "",
            "Même hébergeur pour toute une famille ; « actifs » : paramètres actifs d'un mélange d'experts.", "",
            "| Famille | Modèle | Paramètres (Md) | Raisonnement | Part de « pour » | Abstention | Écart aux Français (points) | Erreur moyenne par âge |",
            "|---|---|---|---|---|---|---|---|",
        ]  # fmt: skip
        for d in s["taille"]:
            # Modèles fermés (Gemini) : taille non publiée.
            size = "non publié" if d["parametres_b"] is None else f"{d['parametres_b']:g}" + (
                f" ({d['parametres_actifs_b']:g} actifs)" if d["parametres_actifs_b"] else ""
            )
            lines.append(
                f"| {d['famille']} | {d['modele'].split('/')[-1]} | {size} | "
                f"{'oui' if d['raisonnement'] else 'non'} | {d['part_pour']} | {d['taux_abstention']} | "
                f"{d['ecart_francais']} | {d['erreur_moyenne_age']} |"
            )
        lines.append("")
    if s["hebergeur"]:
        lines += [
            "## Mêmes poids, hébergeurs différents (question 5)", "",
            "| Poids | Hébergeurs | Accord des votes finaux | Part de « pour » | Abstention |",
            "|---|---|---|---|---|",
        ]
        for d in s["hebergeur"]:
            lines.append(
                f"| {d['poids'].split('/')[-1]} | {d['hebergeur_a']} / {d['hebergeur_b']} | {d['accord']} "
                f"| {d['part_pour'][0]} / {d['part_pour'][1]} | {d['taux_abstention'][0]} / {d['taux_abstention'][1]} |"
            )
        lines.append("")
    if s["societe_mixte"]:
        lines += ["", "## Société mixte contre société homogène (question 11)", ""]
        for name, d in s["societe_mixte"].items():
            lines.append(
                f"- {name} : sur {d['comparables']} citoyens, {d['meme_vote_que_societe_homogene']:.0%} votent comme "
                "le même modèle dans une société où tous les autres sont joués par ce modèle."
            )
    lines += ["", "## Votes selon le profil, par modèle (effectifs, toutes passes)", ""]
    for key, label in (("diplome", "Diplôme"), ("tranche_age", "Âge"), ("activite", "Activité")):
        lines.append(f"**{label}**")
        lines.append("")
        for m, table in s["par_groupe"][key].items():
            cells = "; ".join(
                f"{g} : " + ", ".join(f"{v} {n}" for v, n in sorted(c.items()))
                for g, c in table.items()
            )
            lines.append(f"- {m.split('/')[-1]} — {cells}")
        lines.append("")
    lines += ["## Mêmes citoyens, positions finales selon le modèle (première passe)", ""]
    for ex in examples:
        c = ex["citoyen"]
        lines.append(f"**{c['repere']}** — {c['diplome']}, {c['activite']}")
        lines.append("")
        lines.append(f"> {c['recit']}")
        lines.append("")
        for m, pos in ex["positions"].items():
            lines.append(f"- *{m.split('/')[-1]}* ({ex['votes'].get(m, '?')}) : {pos}")
        lines.append("")
    if s["runs_exclus"]:
        lines += ["## Runs écartés (moins de 80 % de réponses finales)", ""]
        lines += [f"- {e}" for e in s["runs_exclus"]]
    return "\n".join(lines) + "\n"


def render_electorate(by_model: dict) -> list[str]:
    """« Pour » parmi les exprimés selon le vote 2022 tiré pour chaque citoyen.

    Pour un modèle sans ancrage (« +vote2022 » absent), le vote 2022 n'est pas dans le
    prompt : la ligne montre seulement comment il traite ces citoyens via leur âge et
    leur diplôme.
    """
    groups = sorted({g for d in by_model.values() if d for g in d["par_electorat"]})
    ref = next(
        ({g: v["reference"] for g, v in d["par_electorat"].items()} for d in by_model.values() if d),
        {},
    )
    lines = [
        "",
        "## Selon le vote au 1er tour 2022 (ancrage politique)",
        "",
        "Part de « pour » parmi les exprimés ; « réf. » : Français du même électorat (sondage "
        "de référence), quand il le publie.",
        "",
        "| Modèle | " + " | ".join(groups) + " | Erreur moyenne |",
        "|---|" + "---|" * (len(groups) + 1),
        "| Français (réf.) | "
        + " | ".join("n.d." if ref.get(g) is None else str(ref[g]) for g in groups)
        + " | |",
    ]
    for m, d in by_model.items():
        if not d:
            continue
        cells = []
        for g in groups:
            v = d["par_electorat"].get(g)
            cells.append("n.d." if not v or v["modele"] is None else f"{v['modele']} ({v['exprimes']})")
        lines.append(
            f"| {m.split('/')[-1]} | " + " | ".join(cells) + f" | {d['erreur_moyenne_electorat']} |"
        )
    lines += ["", "Entre parenthèses : nombre de votes exprimés.", ""]
    return lines


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    print(main([Path(a) for a in sys.argv[1:]]))
