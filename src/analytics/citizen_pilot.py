"""Analyse du pilote « mêmes citoyens, plusieurs modèles ».

Fonctions pures : lignes de réponses enrichies du profil, résumé par run, accord entre
modèles sur les mêmes citoyens, et rapport Markdown. Les effectifs du pilote sont
petits : les tableaux décrivent, ils ne testent rien.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations

from src.models.debate import DebateState
from src.population.profiles import Citizen, profile_groups

__all__ = ["model_agreement", "profile_groups", "render_report", "response_rows", "summarize_run"]

VOTES = ("pour", "contre", "abstention")


def response_rows(
    run_id: str, modele: str, state: DebateState, citizens_by_agent: dict[int, Citizen]
) -> list[dict]:
    rows: list[dict] = []
    for rs in state.rounds:
        seen: set[int] = set()
        for r in rs.responses:
            seen.add(r.agent_id)
            c = citizens_by_agent[r.agent_id]
            rows.append({
                "run_id": run_id, "modele": modele, "citoyen_id": c.citizen_id,
                "agent_id": r.agent_id, "tour": rs.round_num, "statut": "ok",
                "vote": r.vote.value, "conviction": r.conviction_score,
                "changement_declare": r.position_changed, "position": r.position,
                **profile_groups(c),
            })  # fmt: skip
        for f in rs.failures:
            c = citizens_by_agent[f.agent_id]
            rows.append({
                "run_id": run_id, "modele": modele, "citoyen_id": c.citizen_id,
                "agent_id": f.agent_id, "tour": rs.round_num, "statut": f"manquant ({f.reason})",
                "vote": "", "conviction": "", "changement_declare": "", "position": "",
                **profile_groups(c),
            })  # fmt: skip
    return rows


def _final_and_initial(rows: list[dict]) -> tuple[dict[str, str], dict[str, str]]:
    last = max((r["tour"] for r in rows), default=0)
    final = {r["citoyen_id"]: r["vote"] for r in rows if r["tour"] == last and r["statut"] == "ok"}
    initial = {r["citoyen_id"]: r["vote"] for r in rows if r["tour"] == 0 and r["statut"] == "ok"}
    return final, initial


def summarize_run(rows: list[dict]) -> dict:
    final, initial = _final_and_initial(rows)
    n_citizens = len({r["citoyen_id"] for r in rows})
    counts = Counter(final.values())
    both = [cid for cid in final if cid in initial]
    last = max((r["tour"] for r in rows), default=0)
    convictions = [r["conviction"] for r in rows if r["tour"] == last and r["statut"] == "ok"]
    by_group: dict[str, dict[str, dict[str, int]]] = {}
    groups_of = {r["citoyen_id"]: r for r in rows}
    for key in ("diplome", "tranche_age"):
        table: dict[str, Counter] = {}
        for cid, vote in final.items():
            table.setdefault(groups_of[cid][key], Counter())[vote] += 1
        by_group[key] = {g: dict(c) for g, c in sorted(table.items())}
    return {
        "citoyens": n_citizens,
        "reponses_finales": len(final),
        "manquantes_finales": n_citizens - len(final),
        "votes_finaux": {v: counts.get(v, 0) for v in VOTES},
        "taux_abstention": round(counts.get("abstention", 0) / len(final), 3) if final else None,
        "conviction_moyenne": round(sum(convictions) / len(convictions), 2)
        if convictions
        else None,
        "changements_de_vote": sum(final[c] != initial[c] for c in both),
        "comparables_tour0_final": len(both),
        "par_groupe": by_group,
    }


def model_agreement(final_by_run: dict[str, dict[str, str]]) -> dict:
    """Accord des votes finaux entre runs sur les mêmes citoyens."""
    pairs = {}
    for a, b in combinations(sorted(final_by_run), 2):
        common = final_by_run[a].keys() & final_by_run[b].keys()
        if common:
            same = sum(final_by_run[a][c] == final_by_run[b][c] for c in common)
            pairs[f"{a} / {b}"] = round(same / len(common), 3)
    citizens = set.intersection(*(set(v) for v in final_by_run.values())) if final_by_run else set()
    unanimous = sum(len({final_by_run[r][c] for r in final_by_run}) == 1 for c in citizens)
    return {
        "accord_par_paire": pairs,
        "citoyens_observes_partout": len(citizens),
        "citoyens_vote_identique_tous_modeles": unanimous,
    }


def render_report(meta: dict, summaries: dict[str, dict], agreement: dict) -> str:
    lines = [
        "# Pilote : mêmes citoyens, plusieurs modèles",
        "",
        f"- Date : {meta['date']}",
        f"- Mesure soumise : {meta['sujet']} — {meta['question']}",
        f"- Citoyens : {meta['n_citoyens']} électeurs tirés de `{meta['population']}` (graine {meta['graine']}), un par ménage",
        f"- Tours : {meta['tours']} ; vote {meta['mode_vote']} ; température {meta['temperature']} ; sans RAG",
        f"- Prompt : {meta['prompt_version']} (empreinte {meta['prompt_sha256'][:12]})",
        f"- Coût total estimé : {meta['cout_total_usd']:.4f} $ ({meta['appels']} appels)",
        "",
        "Pilote de faisabilité : un seul tirage par modèle et peu de citoyens. Les chiffres",
        "décrivent ce pilote ; ils ne permettent aucune conclusion générale.",
        "",
        "## Votes finaux par run",
        "",
        "| Run | Modèle | Réponses | Pour | Contre | Abstention | Taux d'abstention | Conviction moyenne | Changements de vote (tour 0 → final) | Coût ($) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for run_id, s in summaries.items():
        v = s["votes_finaux"]
        cost = meta["runs"][run_id]["cout_usd"]
        lines.append(
            f"| {run_id} | {meta['runs'][run_id]['modele']} | {s['reponses_finales']}/{s['citoyens']} "
            f"| {v['pour']} | {v['contre']} | {v['abstention']} | {s['taux_abstention']} "
            f"| {s['conviction_moyenne']} | {s['changements_de_vote']}/{s['comparables_tour0_final']} "
            f"| {cost:.4f} |"
        )
    lines += ["", "## Accord entre modèles sur les mêmes citoyens (vote final)", ""]
    lines.append(
        f"Citoyens observés dans tous les runs homogènes : {agreement['citoyens_observes_partout']} ; "
        f"vote identique pour tous les modèles : {agreement['citoyens_vote_identique_tous_modeles']}."
    )
    lines += ["", "| Paire de runs | Part de votes identiques |", "|---|---|"]
    lines += [f"| {pair} | {share} |" for pair, share in agreement["accord_par_paire"].items()]
    lines += ["", "## Votes finaux selon le diplôme et l'âge (effectifs)", ""]
    for run_id, s in summaries.items():
        lines.append(f"**{run_id}**")
        for key, label in (("diplome", "Diplôme"), ("tranche_age", "Âge")):
            cells = "; ".join(
                f"{g} : " + ", ".join(f"{v} {n}" for v, n in sorted(c.items()))
                for g, c in s["par_groupe"][key].items()
            )
            lines.append(f"- {label} — {cells}")
        lines.append("")
    if meta.get("indisponibles"):
        lines += ["## Modèles écartés au contrôle préalable", ""]
        lines += [f"- {m} : {err}" for m, err in meta["indisponibles"].items()]
    return "\n".join(lines) + "\n"
