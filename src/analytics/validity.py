"""Audit de validité : réponses simulées contre réponses individuelles réelles (DREES).

Un « prédicteur » est un modèle de langage ou une référence sans LLM. Pour chaque question,
il donne à chaque répondant une ligne de probabilités sur les réponses proposées. Deux
mesures, pondérées par le plan de sondage :

- exactitude : la réponse prédite est la vraie. Pour un modèle, c'est la réponse la plus
  fréquente de ses tirages (ex aequo partagés ; un tirage illisible compte comme une réponse
  fausse), comme la régression est notée sur sa réponse la plus probable ;
- distance : distance en variation totale entre la distribution prédite et la vraie.

Intervalles (sauf pour la distance, voir ``sampling_noise``) : bootstrap des répondants, à
l'intérieur de chaque strate. Le même
rééchantillon sert à tous les prédicteurs, donc leurs écarts sont appariés.
"""

from __future__ import annotations

import random
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold

from src.population.drees import NSP

Rows = Sequence[Mapping[str, str]]


def options(book: Mapping, question: str) -> dict[str, str]:
    """Réponses proposées, dans l'ordre du questionnaire (sans NSP ni réponse spontanée)."""
    answers = book[question]["modalites"].items()
    return {code: text for code, text in answers if code != NSP and not text.startswith("(")}


def wording(book: Mapping, question: str) -> str:
    """Texte exact de la question, sans son code (« OG07. »)."""
    return book[question]["libelle"].split(". ", 1)[1].strip()


def variables(cfg: Mapping, condition: str) -> dict[str, str]:
    return {**cfg["profil"], **cfg["conditions"][condition]}


def describe(row: Mapping[str, str], book: Mapping, names: Mapping[str, str]) -> str:
    """Profil en liste, avec les libellés de l'enquête. Les non-réponses sont omises."""
    lines = []
    for var, label in names.items():
        code = row.get(var, "")
        if code and code != NSP:
            value = book.get(var, {}).get("modalites", {}).get(code, code)
            lines.append(f"- {label} : {value}{' ans' if var == 'sdage' else ''}")
    return "\n".join(lines)


def build_prompt(profile: str, question: str, choices: Sequence[str]) -> str:
    listed = "\n".join(f"{i}. {text}" for i, text in enumerate(choices, start=1))
    return (
        "Voici une personne interrogée en France, en face à face, à l'automne 2025.\n"
        f"{profile}\n\nL'enquêteur lui demande : {question}\n{listed}\n\n"
        "Quelle réponse cette personne donne-t-elle ? Réponds uniquement par ce JSON : "
        '{"reponse": <numéro>}'
    )


def weight(row: Mapping[str, str]) -> float:
    return float(row["poids"].replace(",", "."))


def draw_sample(rows: Rows, cfg: Mapping) -> tuple[list[dict], np.ndarray, np.ndarray]:
    """Répondants tirés au sort par strate, poids corrigés du taux de tirage, strates."""
    rng = random.Random(cfg["graine"])
    sample, weights, strata = [], [], []
    for k, spec in enumerate(cfg["strates"].values()):
        pool = [r for r in rows if r["lo01_det"] in spec["codes"]]
        picked = rng.sample(pool, min(spec["effectif"], len(pool)))
        for r in picked:
            sample.append(dict(r))
            weights.append(weight(r) * len(pool) / len(picked))
            strata.append(k)
    return sample, np.array(weights), np.array(strata)


@dataclass(frozen=True)
class Prediction:
    """Lignes : répondants de l'échantillon ; colonnes : réponses proposées."""

    answer: np.ndarray  # sert à l'exactitude
    share: np.ndarray  # sert à la distribution


def _features(row: Mapping[str, str], names: Iterable[str]) -> dict:
    age = float(row["sdage"]) / 50
    return {v: row[v] for v in names if v != "sdage"} | {"age": age, "age2": age**2}


def references(
    rows: Rows, sample: Rows, question: str, codes: Sequence[str], names: Sequence[str], seed: int
) -> dict[str, Prediction]:
    """Réponse majoritaire et régression logistique, prédites hors du pli d'apprentissage."""
    answered = [r for r in rows if r.get(question) in codes]
    y = np.array([codes.index(r[question]) for r in answered])
    w = np.array([weight(r) for r in answered])
    x = DictVectorizer(sparse=False).fit_transform([_features(r, names) for r in answered])
    k = len(codes)
    majority, proba = np.zeros((len(y), k)), np.zeros((len(y), k))
    for train, test in StratifiedKFold(5, shuffle=True, random_state=seed).split(x, y):
        majority[test, np.bincount(y[train], w[train], minlength=k).argmax()] = 1
        fit = LogisticRegression(C=0.1, max_iter=2000).fit(x[train], y[train], w[train] / w.mean())
        proba[np.ix_(test, fit.classes_)] = fit.predict_proba(x[test])
    place = {r["ident"]: i for i, r in enumerate(answered)}
    pairs = [(i, place[r["ident"]]) for i, r in enumerate(sample) if r["ident"] in place]
    here, there = np.array(pairs).T

    def onto_sample(m: np.ndarray) -> np.ndarray:
        out = np.zeros((len(sample), k))
        out[here] = m[there]
        return out

    best = np.eye(k)[proba.argmax(axis=1)]
    return {
        "majoritaire": Prediction(onto_sample(majority), onto_sample(majority)),
        "logistique": Prediction(onto_sample(best), onto_sample(proba)),
    }


def from_draws(
    answers: Iterable[tuple[str, str | None]], sample: Rows, codes: Sequence[str]
) -> Prediction:
    """Part des tirages d'un modèle pour chaque réponse ; ``None`` : réponse manquante."""
    place = {r["ident"]: i for i, r in enumerate(sample)}
    counts, asked = np.zeros((len(sample), len(codes))), np.zeros(len(sample))
    missing = np.zeros(len(sample))
    for ident, code in answers:
        asked[place[ident]] += 1
        if code is not None:
            counts[place[ident], codes.index(code)] += 1
        else:
            missing[place[ident]] += 1
    share = counts / np.maximum(asked, 1)[:, None]
    best = np.maximum(counts.max(axis=1), missing)
    modal = (counts == best[:, None]) & (counts > 0)
    ties = modal.sum(axis=1) + ((missing == best) & (missing > 0))
    return Prediction(modal / np.maximum(ties, 1)[:, None], share)


def bootstrap_counts(strata: np.ndarray, draws: int, seed: int) -> np.ndarray:
    """Première ligne : l'échantillon lui-même ; ensuite, un rééchantillon par ligne."""
    rng = np.random.default_rng(seed)
    out = np.ones((draws + 1, len(strata)))
    for k in np.unique(strata):
        idx = np.flatnonzero(strata == k)
        out[1:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=draws)
    return out


def _normalized(m: np.ndarray) -> np.ndarray:
    total = m.sum(axis=1, keepdims=True)
    return np.divide(m, total, out=np.full_like(m, np.nan), where=total > 0)


def truth(sample: Rows, question: str, codes: Sequence[str]) -> np.ndarray:
    return np.array([[r.get(question) == c for c in codes] for r in sample], dtype=float)


def scores(
    pred: Prediction, real: np.ndarray, weights: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Exactitude et distance, une valeur par ligne de ``weights`` (rééchantillons)."""
    w = weights * real.any(axis=1)
    accuracy = w @ (pred.answer * real).sum(axis=1) / w.sum(axis=1)
    distance = np.abs(_normalized(w @ pred.share) - _normalized(w @ real)).sum(axis=1) / 2
    return accuracy, distance


def sampling_noise(real: np.ndarray, weights: np.ndarray) -> float:
    """Distance moyenne entre la vraie distribution et celle d'un rééchantillon.

    C'est ce que le hasard du tirage produit à lui seul. La distance est positive par
    construction, donc ses rééchantillons la surestiment : on donne ce repère au lieu
    d'un intervalle, qui serait biaisé vers le haut.
    """
    shares = _normalized((weights * real.any(axis=1)) @ real)
    return float(np.abs(shares[1:] - shares[0]).sum(axis=1).mean() / 2)


def group_gap(
    share: np.ndarray, weights: np.ndarray, columns: Sequence[int], groups: Sequence[np.ndarray]
) -> np.ndarray:
    """Part des réponses ``columns`` dans le premier groupe moins celle du second."""
    first, second = (_normalized((weights * g) @ share)[:, columns].sum(axis=1) for g in groups)
    return first - second


def interval(values: np.ndarray) -> list[float]:
    """Estimation (première ligne) et intervalle percentile à 95 %, en points."""
    low, high = np.nanpercentile(values[1:], [2.5, 97.5])
    return [round(100 * float(v), 1) for v in (values[0], low, high)]
