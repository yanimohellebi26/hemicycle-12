"""Construit le site statique de la démo : relecture d'une séance, sans API ni clé.

    python3 -m scripts.build_demo_site               # -> dist/hemicycle-12/
    npx vercel deploy dist/hemicycle-12 --prod --yes

Le site ne contient que la séance en direct (``frontend/index.html``, forcée en
relecture) et la séance enregistrée par ``scripts/record_demo.py``. Le tableau de bord
du projet (``projet.html``, résultats du mémoire) n'est pas publié. Bibliothèque
standard seulement.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
OUT = ROOT / "dist" / "hemicycle-12"
SESSION = "seance-demo.json"
HTML_TAG = '<html lang="fr">'
REPLAY_TAG = '<html lang="fr" data-mode="relecture">'


def build(out: Path = OUT, src: Path = FRONTEND) -> list[Path]:
    if not (src / SESSION).exists():
        raise SystemExit(f"{src / SESSION} absent : lancer d'abord scripts/record_demo.py")
    html = (src / "index.html").read_text()
    if html.count(HTML_TAG) != 1:
        raise SystemExit(f"index.html : balise {HTML_TAG!r} introuvable ou répétée")
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(html.replace(HTML_TAG, REPLAY_TAG))
    shutil.copyfile(src / SESSION, out / SESSION)
    return [out / "index.html", out / SESSION]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sortie", type=Path, default=OUT)
    args = ap.parse_args()
    for path in build(args.sortie):
        print(f"{path.stat().st_size:>8} o  {path}")


if __name__ == "__main__":
    main()
