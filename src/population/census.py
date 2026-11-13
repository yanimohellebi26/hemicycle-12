"""Lecture en flux du recensement INSEE : RP 2022, individus localisés au canton-ou-ville.

Le fichier national (17,5 millions de lignes, 94 variables) est lu directement dans l'archive
ZIP, sans la décompresser. Les membres d'un même ménage (même CANTVILLE et même NUMMI) sont
contigus dans le fichier. On tire donc des **ménages entiers**, avec une probabilité
proportionnelle à leur poids IPONDI, en une seule passe : échantillonnage pondéré sans remise
A-Res (Efraimidis & Spirakis, 2006). Le même passage calcule les distributions pondérées du
recensement entier, qui servent à vérifier l'échantillon.

Champ : personnes vivant en logement ordinaire. Les personnes hors ménage (NUMMI = Z :
maisons de retraite, foyers, prisons, casernes...) sont exclues ; c'est une limite connue.
"""

from __future__ import annotations

import csv
import heapq
import io
import math
import random
import zipfile
from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CENSUS_DIR = ROOT / "data" / "insee" / "rp2022"
CENSUS_ZIP = CENSUS_DIR / "RP2022_indcvi.zip"
CODEBOOK = CENSUS_DIR / "varmod_indcvi_2022.csv"
CENSUS_URL = "https://www.insee.fr/fr/statistiques/8647104"

Row = dict[str, str]

#: Variables dont on mesure la distribution pondérée dans tout le recensement.
MARGINAL_VARS: tuple[str, ...] = (
    "SEXE",
    "AGEREVQ",
    "GS",
    "DIPL",
    "REGION",
    "IMMI",
    "INATC",
    "TACT",
    "STOCD",
    "STAT_CONJ",
)


def is_potential_voter(row: Row) -> bool:
    """Électeur potentiel à la présidentielle : nationalité française et 18 ans ou plus.

    L'inscription sur les listes électorales n'est pas connue du recensement.
    """
    return row.get("INATC") == "1" and int(row.get("AGEREV") or 0) >= 18


def load_codebook(path: Path = CODEBOOK) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    """Retourne (libellés des variables, libellés des modalités par variable)."""
    var_labels: dict[str, str] = {}
    modalities: dict[str, dict[str, str]] = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter=";"):
            var_labels.setdefault(row["COD_VAR"], row["LIB_VAR"])
            modalities[row["COD_VAR"]][row["COD_MOD"]] = row["LIB_MOD"]
    return var_labels, dict(modalities)


def _iter_households(zip_path: Path) -> Iterator[tuple[list[str], list[list[str]]]]:
    """Yield (header, members) for each ordinary household, in file order."""
    with zipfile.ZipFile(zip_path) as archive:
        name = next(
            n
            for n in archive.namelist()
            if n.upper().startswith("FD_") and n.lower().endswith(".csv")
        )
        with archive.open(name) as raw:
            reader = csv.reader(io.TextIOWrapper(raw, encoding="utf-8", newline=""), delimiter=";")
            header = next(reader)
            i_cant, i_num = header.index("CANTVILLE"), header.index("NUMMI")
            current_key: tuple[str, str] | None = None
            members: list[list[str]] = []
            for values in reader:
                if values[i_num] == "Z":  # hors ménage
                    continue
                key = (values[i_cant], values[i_num])
                if key != current_key and members:
                    yield header, members
                    members = []
                current_key = key
                members.append(values)
            if members:
                yield header, members


@dataclass
class CensusSample:
    households: list[list[Row]]
    persons_in_scope: int = 0
    households_in_scope: int = 0
    weighted_population: float = 0.0
    weighted_voters: float = 0.0
    marginals: dict[str, dict[str, float]] = field(default_factory=dict)
    voter_marginals: dict[str, dict[str, float]] = field(default_factory=dict)


def sample_households(
    n_households: int,
    *,
    seed: int,
    zip_path: Path = CENSUS_ZIP,
    departements: frozenset[str] | None = None,
    keep: Callable[[Row], bool] | None = None,
) -> CensusSample:
    """Tire ``n_households`` ménages proportionnellement à leur poids, en un passage.

    ``departements`` restreint le tirage à des départements (codes DEPT) ;
    ``keep`` est un filtre libre appliqué à la première personne de chaque ménage.
    """
    if n_households < 1:
        raise ValueError("n_households doit être positif")
    rng = random.Random(seed)
    heap: list[tuple[float, int, list[list[str]]]] = []
    marg: dict[str, defaultdict[str, float]] = {v: defaultdict(float) for v in MARGINAL_VARS}
    vmarg: dict[str, defaultdict[str, float]] = {v: defaultdict(float) for v in MARGINAL_VARS}
    sample = CensusSample(households=[])
    header: list[str] = []
    idx: dict[str, int] = {}
    for order, (header, members) in enumerate(_iter_households(zip_path)):
        if not idx:
            idx = {name: i for i, name in enumerate(header)}
        first = members[0]
        if departements is not None and first[idx["DEPT"]] not in departements:
            continue
        if keep is not None and not keep(dict(zip(header, first, strict=True))):
            continue
        weight = float(first[idx["IPONDI"]])
        sample.households_in_scope += 1
        for values in members:
            w = float(values[idx["IPONDI"]])
            sample.persons_in_scope += 1
            sample.weighted_population += w
            voter = values[idx["INATC"]] == "1" and int(values[idx["AGEREV"]] or 0) >= 18
            if voter:
                sample.weighted_voters += w
            for var in MARGINAL_VARS:
                code = values[idx[var]]
                marg[var][code] += w
                if voter:
                    vmarg[var][code] += w
        # A-Res : clé = log(u) / w, on garde les n plus grandes clés.
        key = math.log(1.0 - rng.random()) / weight
        if len(heap) < n_households:
            heapq.heappush(heap, (key, order, members))
        elif key > heap[0][0]:
            heapq.heapreplace(heap, (key, order, members))
    sample.households = [
        [dict(zip(header, values, strict=True)) for values in members]
        for _, _, members in sorted(heap, key=lambda item: item[1])
    ]
    sample.marginals = {v: dict(c) for v, c in marg.items()}
    sample.voter_marginals = {v: dict(c) for v, c in vmarg.items()}
    return sample


def total_variation(sample_counts: dict[str, float], population: dict[str, float]) -> float:
    """Distance de variation totale entre deux distributions (0 = identiques, 1 = disjointes)."""
    n_s, n_p = sum(sample_counts.values()), sum(population.values())
    if not n_s or not n_p:
        return float("nan")
    keys = set(sample_counts) | set(population)
    return 0.5 * sum(abs(sample_counts.get(k, 0) / n_s - population.get(k, 0) / n_p) for k in keys)
