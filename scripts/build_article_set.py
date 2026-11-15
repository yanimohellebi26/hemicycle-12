"""Réunit le jeu d'articles choisis (config/jeu_articles.yaml) et la collecte locale.

python -m scripts.build_article_set

Écrit data/medias/jeu_articles.json : les énoncés du test de crédulité et les articles
d'exposition, chacun avec son chapô et la fiche de son média. Gratuit, aucun appel.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from src.scraping.curated import ARTICLE_SET_PATH, load_article_set, materialize
from src.scraping.media import STORE_DIR


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--selection", type=Path, default=ARTICLE_SET_PATH)
    parser.add_argument("--collecte", type=Path, default=STORE_DIR / "articles.jsonl")
    parser.add_argument("--sortie", type=Path, default=STORE_DIR / "jeu_articles.json")
    args = parser.parse_args()
    selection = load_article_set(args.selection)
    full = materialize(selection, args.collecte)
    args.sortie.write_text(json.dumps(full, ensure_ascii=False, indent=1), encoding="utf-8")
    kinds = Counter(s.type for s in selection.credulite)
    print(f"Crédulité : {len(selection.credulite)} énoncés ({dict(kinds)})")
    for topic, arts in selection.exposition.items():
        print(f"Exposition {topic} : {len(arts)} articles ({dict(Counter(a.sens for a in arts))})")
    print(f"Jeu complet -> {args.sortie}")


if __name__ == "__main__":
    main()
