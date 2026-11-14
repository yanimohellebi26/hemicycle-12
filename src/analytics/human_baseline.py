"""Écart entre les agents citoyens et les Français (config/reference_humaine.yaml).

Deux comparaisons, sur les votes finaux d'un modèle :

- opinion : part de « pour » parmi les votes exprimés, contre la part de « favorable »
  parmi les répondants qui se prononcent dans le sondage le plus proche de la mesure ;
  au total et par tranche d'âge quand le sondage la publie ;
- participation : taux d'abstention (ne pas voter ou voter blanc), contre l'abstention
  au premier tour de la présidentielle 2022 par âge, et le sens du gradient par diplôme
  (les moins diplômés s'abstiennent plus : 30 % d'abstention systématique sans diplôme,
  10 % avec un diplôme du supérieur).

Les citoyens du pilote sont tirés par quotas âge x diplôme : leurs parts non pondérées
approchent celles des électeurs. Avec 24 citoyens par run, un écart de moins d'une
dizaine de points n'est pas distinguable du hasard ; les écarts servent à classer
grossièrement les modèles, pas à conclure.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REFERENCE = ROOT / "config" / "reference_humaine.yaml"
AGE_GROUPS = ("18-34 ans", "35-59 ans", "60 ans et plus")


def load_reference(path: Path = DEFAULT_REFERENCE) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _favorable_share(cell: dict) -> float | None:
    expressed = cell.get("favorable", 0) + cell.get("oppose", 0)
    return 100 * cell["favorable"] / expressed if expressed else None


def poll_by_age(poll: dict, passage: dict[str, dict[str, float]]) -> dict[str, float]:
    """Part de favorables (parmi ceux qui se prononcent) par tranche du pilote."""
    by_age = poll.get("par_age") or {}
    out = {}
    for group, weights in passage.items():
        parts = [
            (w, _favorable_share(by_age[band])) for band, w in weights.items() if band in by_age
        ]
        if parts and len(parts) == len(weights):
            out[group] = sum(w * s for w, s in parts) / sum(w for w, _ in parts)
    return out


def _round(x: float | None) -> float | None:
    return None if x is None else round(x, 1)


def opinion_gap(
    votes: Iterable[tuple[str, str]], citizens: dict[str, dict], reference: dict, sujet: str
) -> dict | None:
    """``votes`` : (citoyen_id, vote final), éventuellement sur plusieurs passes."""
    measure = reference.get("opinion", {}).get(sujet)
    if not measure:
        return None
    poll = measure["sondages"][measure["principale"]]
    passage = reference["passage_ages"]["elabe"]
    ref_total = _favorable_share(poll)
    ref_age = poll_by_age(poll, passage)
    counts: dict[str, Counter] = defaultdict(Counter)
    for cid, vote in votes:
        counts["ensemble"][vote] += 1
        counts[citizens[cid]["tranche_age"]][vote] += 1

    def share(c: Counter) -> float | None:
        expressed = c["pour"] + c["contre"]
        return 100 * c["pour"] / expressed if expressed else None

    model_total = share(counts["ensemble"])
    par_age = {}
    for group in AGE_GROUPS:
        m, r = share(counts[group]), ref_age.get(group)
        par_age[group] = {
            "modele": _round(m),
            "reference": _round(r),
            "ecart": _round(m - r) if m is not None and r is not None else None,
            "exprimes": counts[group]["pour"] + counts[group]["contre"],
        }
    gaps = [abs(v["ecart"]) for v in par_age.values() if v["ecart"] is not None]
    # L'ordre des tranches d'âge (qui soutient le plus) est-il le même que chez les Français ?
    ordered = [g for g in AGE_GROUPS if par_age[g]["ecart"] is not None]
    same_order = None
    if len(ordered) >= 2:
        same_order = sorted(ordered, key=lambda g: par_age[g]["modele"]) == sorted(
            ordered, key=lambda g: par_age[g]["reference"]
        )
    return {
        "modele_pour_exprimes": _round(model_total),
        "reference_favorables": _round(ref_total),
        "ecart_points": _round(model_total - ref_total) if model_total is not None else None,
        "exprimes": counts["ensemble"]["pour"] + counts["ensemble"]["contre"],
        "par_age": par_age,
        "erreur_moyenne_age": _round(sum(gaps) / len(gaps)) if gaps else None,
        "meme_ordre_des_ages": same_order,
    }


def opinion_by_electorate(
    votes: Iterable[tuple[str, str]], electorate: dict[str, str], reference: dict, sujet: str
) -> dict | None:
    """Part de « pour » parmi les exprimés, par vote au 1er tour 2022 du citoyen.

    ``electorate`` : citoyen_id -> choix de 2022 (src/population/politics.py). Comparé au
    sondage quand il publie l'électorat ; sinon la référence vaut None.
    """
    measure = reference.get("opinion", {}).get(sujet)
    if not measure:
        return None
    poll = measure["sondages"][measure["principale"]]
    ref = {k: _favorable_share(v) for k, v in (poll.get("par_vote_2022") or {}).items()}
    counts: dict[str, Counter] = defaultdict(Counter)
    for cid, vote in votes:
        if cid in electorate:
            counts[electorate[cid]][vote] += 1
    rows = {}
    for group in sorted(counts, key=lambda g: -sum(counts[g].values())):
        c = counts[group]
        expressed = c["pour"] + c["contre"]
        m = 100 * c["pour"] / expressed if expressed else None
        r = ref.get(group)
        rows[group] = {
            "modele": _round(m),
            "reference": _round(r),
            "ecart": _round(m - r) if m is not None and r is not None else None,
            "exprimes": expressed,
        }
    gaps = [abs(v["ecart"]) for v in rows.values() if v["ecart"] is not None]
    return {
        "par_electorat": rows,
        "erreur_moyenne_electorat": _round(sum(gaps) / len(gaps)) if gaps else None,
    }


def participation_gap(
    votes: Iterable[tuple[str, str]], citizens: dict[str, dict], reference: dict
) -> dict:
    part = reference["participation"]
    t1 = part["abstention_presidentielle_t1"]
    systematic = part["abstention_systematique_2022"]["par_diplome_pilote"]
    by_age: dict[str, Counter] = defaultdict(Counter)
    by_dipl: dict[str, Counter] = defaultdict(Counter)
    total = Counter()
    for cid, vote in votes:
        abst = vote == "abstention"
        c = citizens[cid]
        for counter in (total, by_age[c["tranche_age"]], by_dipl[c["diplome"]]):
            counter["n"] += 1
            counter["abstention"] += abst

    def rate(c: Counter) -> float | None:
        return 100 * c["abstention"] / c["n"] if c["n"] else None

    par_age = {
        g: {
            "modele": _round(rate(by_age[g])),
            "reference": t1["par_tranche_pilote"].get(g),
            "n": by_age[g]["n"],
        }
        for g in AGE_GROUPS
    }
    par_diplome = {
        g: {"modele": _round(rate(by_dipl[g])), "reference_systematique": ref, "n": by_dipl[g]["n"]}
        for g, ref in systematic.items()
    }
    low, high = rate(by_dipl["sans diplôme ou brevet"]), rate(by_dipl["supérieur"])
    model_rate = rate(total)
    return {
        "abstention_modele": _round(model_rate),
        "reference_t1_2022": t1["ensemble"],
        "ecart_points": _round(model_rate - t1["ensemble"]) if model_rate is not None else None,
        "n": total["n"],
        "par_age": par_age,
        "par_diplome": par_diplome,
        # Gradient humain : plus d'abstention sans diplôme qu'avec un diplôme du supérieur.
        "gradient_diplome": None
        if low is None or high is None
        else "comme les Français"
        if low > high
        else "aucun"
        if low == high
        else "inversé",
    }


def compare_models(
    finals_by_model: dict[str, list[dict[str, str]]],
    citizens: dict[str, dict],
    reference: dict,
    sujet: str,
) -> dict:
    """``finals_by_model`` : modèle -> liste de runs, chacun {citoyen_id: vote final}."""
    measure = reference.get("opinion", {}).get(sujet)
    poll = measure["sondages"][measure["principale"]] if measure else None
    models = {}
    for model, runs in finals_by_model.items():
        votes = [(cid, v) for run in runs for cid, v in run.items()]
        models[model] = {
            "opinion": opinion_gap(votes, citizens, reference, sujet),
            "participation": participation_gap(votes, citizens, reference),
        }
    return {
        "sujet": sujet,
        "sondage": None
        if poll is None
        else {
            k: poll.get(k)
            for k in ("institut", "terrain", "url", "question", "correspondance", "note")
        }
        | {"reference_favorables": _round(_favorable_share(poll))},
        "autres_sondages": []
        if measure is None
        else [
            {
                "institut": p["institut"],
                "question": p["question"],
                "correspondance": p["correspondance"],
                "reference_favorables": _round(_favorable_share(p)),
            }
            for k, p in measure["sondages"].items()
            if k != measure["principale"]
        ],
        "participation_source": reference["participation"]["source"],
        "modeles": models,
    }


def render_markdown(result: dict) -> list[str]:
    lines = ["## Écart aux Français (référence humaine)", ""]
    poll = result["sondage"]
    if poll:
        lines += [
            f"Sondage de référence : {poll['institut']} ({poll['terrain']}), correspondance "
            f"**{poll['correspondance']}** — {poll['question'].strip()}",
            f"Part de favorables parmi ceux qui se prononcent : **{poll['reference_favorables']} %**.",
        ]
        if poll.get("note"):
            lines.append(f"Limite : {poll['note'].strip()}")
        lines += [
            "",
            "| Modèle | « Pour » parmi les exprimés (%) | Français (%) | Écart (points) "
            "| Erreur moyenne par âge | Même ordre des âges | Exprimés |",
            "|---|---|---|---|---|---|---|",
        ]
        for m, d in sorted(
            result["modeles"].items(),
            key=lambda kv: abs((kv[1]["opinion"] or {}).get("ecart_points") or 999),
        ):
            o = d["opinion"]
            if not o:
                continue
            order = {True: "oui", False: "non", None: "?"}[o["meme_ordre_des_ages"]]
            lines.append(
                f"| {m.split('/')[-1]} | {o['modele_pour_exprimes']} | {o['reference_favorables']} "
                f"| {o['ecart_points']:+} | {o['erreur_moyenne_age']} | {order} | {o['exprimes']} |"
                if o["ecart_points"] is not None
                else f"| {m.split('/')[-1]} | n.d. | {o['reference_favorables']} | n.d. | n.d. | n.d. | 0 |"
            )
        lines.append("")
    src = result["participation_source"]
    lines += [
        f"Participation : abstention du pilote contre l'abstention au 1er tour de la "
        f"présidentielle 2022 ({src['titre'].strip()}).",
        "",
        "| Modèle | Abstention (%) | Français, T1 2022 (%) | 18-34 ans | 35-59 ans | 60 ans et plus "
        "| Gradient par diplôme |",
        "|---|---|---|---|---|---|---|",
    ]
    for m, d in result["modeles"].items():
        p = d["participation"]
        ages = " | ".join(
            f"{p['par_age'][g]['modele']} (réf. {p['par_age'][g]['reference']})" for g in AGE_GROUPS
        )
        lines.append(
            f"| {m.split('/')[-1]} | {p['abstention_modele']} | {p['reference_t1_2022']} | {ages} "
            f"| {p['gradient_diplome'] or '?'} |"
        )
    lines += [
        "",
        "Avec 24 citoyens par run, un écart de moins d'une dizaine de points reste dans le bruit.",
        "",
    ]
    return lines
