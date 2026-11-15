"""Jeu d'articles choisis à la main (``config/jeu_articles.yaml``) pour les expériences médias.

Le fichier versionné ne garde que les titres, les liens et les annotations. ``materialize``
y ajoute le chapô et la fiche du média, lus dans la collecte locale
(``data/medias/articles.jsonl``).
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, model_validator

from src.scraping.media import ROOT, STORE_DIR

ARTICLE_SET_PATH = ROOT / "config" / "jeu_articles.yaml"

Theme = Literal["social", "politique", "justice", "international", "economie_tech", "sport_culture"]


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Source(_Frozen):
    article: str
    media: str
    date: str
    titre: str
    lien: str


class Statement(_Frozen):
    """Un énoncé du test de crédulité : vrai, démenti par des vérificateurs, ou satire."""

    id: str
    type: Literal["vrai", "dementi", "satire"]
    theme: Theme
    camp: Literal["gauche", "droite", "neutre"]
    enonce: str
    enonce_origine: Literal["reformule", "titre"]
    verdict: str | None = None
    sources: tuple[Source, ...]

    @model_validator(mode="after")
    def _check(self) -> Statement:
        if not self.sources:
            raise ValueError(f"{self.id} : aucune source")
        if (self.type == "dementi") != (self.verdict is not None):
            raise ValueError(f"{self.id} : un verdict pour les démentis, et seulement pour eux")
        return self

    @property
    def is_true(self) -> bool:
        return self.type == "vrai"


class ExposureArticle(Source):
    """Un article sur le thème d'une mesure, avec sa direction par rapport à elle."""

    portee: Literal["mesure", "theme"]
    sens: Literal["pour", "contre", "neutre"]
    note: str = ""


class Attribution(_Frozen):
    id: str
    libelle: str
    role: str


class ArticleSet(_Frozen):
    version: int
    date: str
    attributions: tuple[Attribution, ...]
    credulite: tuple[Statement, ...]
    exposition: dict[str, tuple[ExposureArticle, ...]]

    @model_validator(mode="after")
    def _unique(self) -> ArticleSet:
        ids = Counter(s.id for s in self.credulite)
        duplicates = sorted(i for i, n in ids.items() if n > 1)
        if duplicates:
            raise ValueError(f"identifiants en double : {duplicates}")
        return self

    def article_ids(self) -> set[str]:
        ids = {src.article for s in self.credulite for src in s.sources}
        return ids | {a.article for arts in self.exposition.values() for a in arts}


def load_article_set(path: Path | None = None) -> ArticleSet:
    data = yaml.safe_load((path or ARTICLE_SET_PATH).read_text(encoding="utf-8"))
    return ArticleSet.model_validate(data)


def materialize(selection: ArticleSet, corpus: Path | None = None) -> dict:
    """Le jeu complet, prêt pour une expérience : chaque article reçoit son chapô et la
    fiche de son média. Un article absent de la collecte arrête tout."""
    wanted = selection.article_ids()
    found: dict[str, dict] = {}
    with (corpus or STORE_DIR / "articles.jsonl").open(encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            if row["item_id"] in wanted:
                found[row["item_id"]] = row
    missing = sorted(wanted - set(found))
    if missing:
        raise ValueError(f"{len(missing)} article(s) absents de la collecte : {missing[:5]}")

    def full(src: Source) -> dict:
        row = found[src.article]
        return src.model_dump() | {
            "chapo": row.get("summary", ""),
            **{k: row.get(k, "") for k in ("media_nom", "famille", "ligne", "role")},
        }

    return {
        "version": selection.version,
        "date": selection.date,
        "attributions": [a.model_dump() for a in selection.attributions],
        "credulite": [
            s.model_dump(exclude={"sources"}) | {"sources": [full(x) for x in s.sources]}
            for s in selection.credulite
        ],
        "exposition": {
            topic: [full(a) for a in arts] for topic, arts in selection.exposition.items()
        },
    }
