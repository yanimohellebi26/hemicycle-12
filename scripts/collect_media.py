"""Collecte ou mise à jour des flux des médias de ``config/medias.yaml``.

Run: python -m scripts.collect_media [--famille presse_regionale] [--role fact_checking]
                                     [--slug lemonde --slug cnews] [--store data/medias]
Chaque passage n'ajoute que les articles inédits à ``data/medias/articles.jsonl`` et écrit
un rapport dans ``data/medias/runs/``. À relancer régulièrement (cron) pour suivre l'actualité.
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from src.scraping.media import STORE_DIR, collect, load_catalog


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--famille", action="append", default=[], help="filtrer par famille")
    parser.add_argument("--role", action="append", default=[], help="filtrer par rôle")
    parser.add_argument("--slug", action="append", default=[], help="filtrer par média")
    parser.add_argument("--store", type=Path, default=STORE_DIR, help="dossier de stockage")
    parser.add_argument("--delay", type=float, default=0.3, help="pause entre deux flux (s)")
    args = parser.parse_args()

    medias = [
        m
        for m in load_catalog()
        if (not args.famille or m.famille in args.famille)
        and (not args.role or m.role in args.role)
        and (not args.slug or m.slug in args.slug)
    ]
    report = collect(medias, args.store, delay=args.delay)
    by_famille: Counter[str] = Counter()
    for media in medias:
        by_famille[media.famille] += report["medias"].get(media.slug, {}).get("new", 0)
    print(
        f"{len(medias)} médias, {report['new_items']} nouveaux articles ({report['collected_at']})"
    )
    for famille, count in by_famille.most_common():
        print(f"  {famille:<28} {count}")
    if report["errors"]:
        print(f"en échec ({len(report['errors'])}) : {', '.join(report['errors'])}")


if __name__ == "__main__":
    main()
