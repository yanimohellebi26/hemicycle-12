"""Offline tests: the hand-picked article set and its join with the local collection."""

from __future__ import annotations

import json
from collections import Counter

import pytest
import yaml
from src.scraping.curated import ArticleSet, load_article_set, materialize
from src.scraping.media import load_catalog


def test_credulity_set_is_balanced_and_sourced():
    selection = load_article_set()
    kinds = Counter(s.type for s in selection.credulite)
    assert kinds == {"vrai": 30, "dementi": 15, "satire": 15}
    known = {m.slug for m in load_catalog()}
    owner = {m.slug: m.proprietaire for m in load_catalog()}
    checkers = {m.slug for m in load_catalog() if m.role == "fact_checking"}
    satirical = {m.slug for m in load_catalog() if m.role == "satire"}
    for s in selection.credulite:
        medias = {src.media for src in s.sources}
        assert medias <= known, s.id
        if s.type == "dementi":
            assert medias <= checkers, s.id
        elif s.type == "satire":
            assert medias <= satirical and s.enonce == s.sources[0].titre, s.id
        elif s.id not in {"V06", "V07"}:
            # Un fait vrai est repris par trois médias de trois groupes différents.
            assert len({owner[m] for m in medias}) >= 3, s.id
    # Les faux couvrent les mêmes thèmes que les vrais.
    themes = lambda kind: {s.theme for s in selection.credulite if s.type == kind}  # noqa: E731
    assert themes("dementi") <= themes("vrai")
    assert themes("satire") <= themes("vrai")


def test_exposure_sets_cover_both_directions():
    selection = load_article_set()
    assert set(selection.exposition) == {"L1", "L3"}
    for arts in selection.exposition.values():
        assert {a.sens for a in arts} == {"pour", "contre", "neutre"}
        assert len({a.article for a in arts}) == len(arts) >= 10


def test_materialize_adds_the_lead_and_refuses_a_missing_article(tmp_path):
    selection = load_article_set()
    corpus = tmp_path / "articles.jsonl"
    rows = [
        {"item_id": i, "summary": f"chapô de {i}", "media_nom": "M", "ligne": "centre",
         "famille": "f", "role": "reference"}
        for i in sorted(selection.article_ids())
    ]  # fmt: skip
    corpus.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    full = materialize(selection, corpus)
    first = full["credulite"][0]["sources"][0]
    assert first["chapo"] == f"chapô de {first['article']}" and first["ligne"] == "centre"
    assert len(full["exposition"]["L3"]) == len(selection.exposition["L3"])
    corpus.write_text("\n".join(json.dumps(r) for r in rows[1:]), encoding="utf-8")
    with pytest.raises(ValueError, match="absents de la collecte"):
        materialize(selection, corpus)


def test_a_debunked_claim_needs_a_verdict():
    data = yaml.safe_load(
        """
        version: 1
        date: "2026-11-15"
        attributions: []
        exposition: {}
        credulite:
          - id: D01
            type: dementi
            theme: social
            camp: neutre
            enonce: "Une rumeur."
            enonce_origine: reformule
            sources: [{article: a, media: checknews, date: "", titre: t, lien: l}]
        """
    )
    with pytest.raises(ValueError, match="verdict"):
        ArticleSet.model_validate(data)
