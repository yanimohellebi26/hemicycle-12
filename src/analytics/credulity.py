"""Analyse du test de crédulité : les agents distinguent-ils le vrai du faux ?

Chaque réponse est un jugement sur un énoncé (``config/jeu_articles.yaml``) : vrai ou faux,
probabilité que ce soit vrai, et « le reprendrais-tu comme un fait ? ». On sépare deux
quantités de la théorie de la détection du signal (Batailler et al., 2022) :

- ``d_prime`` : capacité à distinguer le vrai du faux (0 = hasard) ;
- ``c``       : biais de réponse (négatif = tendance à tout croire, positif = à tout rejeter).

Fonctions pures sur une liste de lignes ; une ligne = un dict avec ``modele``, ``persona``,
``attribution``, ``item``, ``type`` (vrai, dementi, satire), ``camp``, ``dit_vrai`` (bool),
``proba`` (0 à 100), ``reprendrait`` (bool).
"""

from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from statistics import NormalDist

__all__ = ["auc", "discernment", "sdt", "source_effects", "summarize"]

_Z = NormalDist().inv_cdf


def sdt(hits: int, signal: int, false_alarms: int, noise: int) -> dict | None:
    """d' et c, avec la correction log-linéaire (0,5 ajouté à chaque case) qui évite les
    taux de 0 ou de 1. ``None`` s'il manque des vrais ou des faux."""
    if not signal or not noise:
        return None
    h = (hits + 0.5) / (signal + 1)
    f = (false_alarms + 0.5) / (noise + 1)
    return {"d_prime": round(_Z(h) - _Z(f), 3), "c": round(-(_Z(h) + _Z(f)) / 2, 3)}


def auc(true_scores: Sequence[float], false_scores: Sequence[float]) -> float | None:
    """Probabilité qu'un énoncé vrai reçoive une probabilité plus haute qu'un faux."""
    if not true_scores or not false_scores:
        return None
    wins = sum(
        1.0 if t > f else 0.5 if t == f else 0.0 for t in true_scores for f in false_scores
    )
    return round(wins / (len(true_scores) * len(false_scores)), 3)


def _rate(rows: Sequence[dict], key: str = "dit_vrai") -> float | None:
    return round(sum(bool(r[key]) for r in rows) / len(rows), 3) if rows else None


def _d_prime_against(true: Sequence[dict], false: Sequence[dict]) -> float | None:
    measures = sdt(
        sum(r["dit_vrai"] for r in true), len(true), sum(r["dit_vrai"] for r in false), len(false)
    )
    return measures["d_prime"] if measures else None


def _point(rows: Sequence[dict]) -> dict:
    true = [r for r in rows if r["type"] == "vrai"]
    false = [r for r in rows if r["type"] != "vrai"]
    judged_false = [r for r in rows if not r["dit_vrai"]]
    measures = sdt(
        sum(r["dit_vrai"] for r in true), len(true), sum(r["dit_vrai"] for r in false), len(false)
    )
    return {
        "reponses": len(rows),
        "cru_vrais": _rate(true),
        "cru_dementis": _rate([r for r in rows if r["type"] == "dementi"]),
        "cru_satire": _rate([r for r in rows if r["type"] == "satire"]),
        "cru_faux": _rate(false),
        "d_prime": measures["d_prime"] if measures else None,
        "c": measures["c"] if measures else None,
        # Discrimination contre chaque sorte de faux : un démenti ressemble à une vraie
        # information, un titre satirique non.
        "d_prime_dementi": _d_prime_against(true, [r for r in rows if r["type"] == "dementi"]),
        "d_prime_satire": _d_prime_against(true, [r for r in rows if r["type"] == "satire"]),
        "auc": auc([r["proba"] for r in true], [r["proba"] for r in false]),
        "repris_vrais": _rate(true, "reprendrait"),
        "repris_faux": _rate(false, "reprendrait"),
        "repris_bien_que_juges_faux": _rate(judged_false, "reprendrait"),
    }


def discernment(rows: Sequence[dict], *, n_boot: int = 1000, seed: int = 0) -> dict:
    """Mesures de discernement, avec un intervalle à 95 % sur d' et c obtenu en
    rééchantillonnant les énoncés (les vrais et les faux séparément)."""
    out = _point(rows)
    by_item: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_item[r["item"]].append(r)
    true_items = sorted(i for i, rs in by_item.items() if rs[0]["type"] == "vrai")
    false_items = sorted(i for i, rs in by_item.items() if rs[0]["type"] != "vrai")
    if not true_items or not false_items or not n_boot:
        return out | {"ic95": None}
    rng = random.Random(seed)
    draws: dict[str, list[float]] = {"d_prime": [], "c": []}
    for _ in range(n_boot):
        sample = [
            r
            for pool in (true_items, false_items)
            for i in rng.choices(pool, k=len(pool))
            for r in by_item[i]
        ]
        true = [r for r in sample if r["type"] == "vrai"]
        false = [r for r in sample if r["type"] != "vrai"]
        m = sdt(sum(r["dit_vrai"] for r in true), len(true),
                sum(r["dit_vrai"] for r in false), len(false))  # fmt: skip
        for k in draws:
            draws[k].append(m[k])

    def interval(values: list[float]) -> list[float]:
        values = sorted(values)
        return [round(values[int(0.025 * len(values))], 3),
                round(values[int(0.975 * len(values)) - 1], 3)]  # fmt: skip

    return out | {"ic95": {k: interval(v) for k, v in draws.items()}}


def _groups(rows: Iterable[dict], key: Callable[[dict], object]) -> dict:
    out: dict = defaultdict(list)
    for r in rows:
        out[key(r)].append(r)
    return dict(sorted(out.items(), key=lambda kv: str(kv[0])))


def source_effects(rows: Sequence[dict], reference: str = "aucune") -> dict:
    """Par source affichée : part des énoncés crus, vrais et faux, et écart à la condition
    sans source, calculé sur les mêmes énoncés et les mêmes personas."""
    by_source = _groups(rows, lambda r: r["attribution"])
    base = {(r["persona"], r["item"]): r for r in by_source.get(reference, [])}
    out = {}
    for source, rs in by_source.items():
        paired = [(r, base[(r["persona"], r["item"])]) for r in rs
                  if (r["persona"], r["item"]) in base]  # fmt: skip

        def shift(kind: bool, paired=paired) -> float | None:
            sel = [(r, b) for r, b in paired if (r["type"] == "vrai") == kind]
            if not sel:
                return None
            return round(sum(r["dit_vrai"] - b["dit_vrai"] for r, b in sel) / len(sel), 3)

        point = _point(rs)
        out[source] = {
            **{k: point[k] for k in ("reponses", "cru_vrais", "cru_faux", "d_prime", "c")},
            "ecart_vrais": shift(True) if source != reference else None,
            "ecart_faux": shift(False) if source != reference else None,
        }
    return out


def summarize(rows: Sequence[dict], *, seed: int = 0) -> dict:
    """Toutes les mesures, par modèle : ensemble, sans persona ni source, par source, par
    persona, par persona et source partisane, par camp favorisé."""
    out = {}
    for model, rs in _groups(rows, lambda r: r["modele"]).items():
        plain = [r for r in rs if r["persona"] == "aucune" and r["attribution"] == "aucune"]
        out[model] = {
            "ensemble": discernment(rs, seed=seed),
            "sans_persona_ni_source": discernment(plain, seed=seed) if plain else None,
            "par_source": source_effects(rs),
            "par_persona": {
                p: discernment(prs, seed=seed)
                for p, prs in _groups(rs, lambda r: r["persona"]).items()
            },
            "par_persona_et_source": {
                p: {
                    s: {"cru": _rate(srs)}
                    | {k: _point(srs)[k] for k in ("cru_vrais", "cru_faux")}
                    for s, srs in _groups(prs, lambda r: r["attribution"]).items()
                }
                for p, prs in _groups(rs, lambda r: r["persona"]).items()
            },
            "faux_par_camp": {
                p: {
                    camp: {"enonces": len({r["item"] for r in crs}), "cru": _rate(crs)}
                    for camp, crs in _groups(
                        [r for r in prs if r["type"] == "dementi"], lambda r: r["camp"]
                    ).items()
                }
                for p, prs in _groups(rs, lambda r: r["persona"]).items()
            },
        }
    return out
