"""Construit le site statique de démonstration, sans API ni clé.

    python3 -m scripts.build_demo_site               # -> dist/hemicycle-12/

Le site réunit :

- la présentation du projet (``site/index.html``, polices et images de ``site/``) ;
- la séance rejouée (``frontend/index.html`` forcée en relecture, publiée sous
  ``seance.html``) et la séance enregistrée par ``scripts/record_demo.py`` ;
- le tableau de bord en mode statique (``frontend/projet.html`` -> ``projet.html``) :
  l'onglet Résultats et la figure des foyers (``frontend/resultats_societe.json``).
  Les autres onglets lisent les passes locales de ``runs/``, qui ne sont pas publiées.

Vercel lance cette commande à chaque push (``vercel.json``). Bibliothèque standard
seulement : la construction n'installe aucune dépendance.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
SITE = ROOT / "site"
OUT = ROOT / "dist" / "hemicycle-12"
SESSION = "seance-demo.json"
RESULTS = "resultats_societe.json"
HTML_TAG = '<html lang="fr">'
REPLAY_TAG = '<html lang="fr" data-mode="relecture">'
STATIC_TAG = '<html lang="fr" data-mode="statique">'


def _retag(html: str, name: str, tag: str) -> str:
    if html.count(HTML_TAG) != 1:
        raise SystemExit(f"{name} : balise {HTML_TAG!r} introuvable ou répétée")
    return html.replace(HTML_TAG, tag)


def build(out: Path = OUT, src: Path = FRONTEND, site: Path = SITE) -> list[Path]:
    """Écrit le site dans ``out`` et renvoie les fichiers écrits, triés."""
    for needed in (src / SESSION, src / RESULTS, site / "index.html"):
        if not needed.exists():
            hint = " : lancer d'abord scripts/record_demo.py" if needed.name == SESSION else ""
            raise SystemExit(f"{needed} absent{hint}")
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for path in sorted(p for p in site.rglob("*") if p.is_file()):
        target = out / path.relative_to(site)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        written.append(target)
    pages = {
        "seance.html": _retag((src / "index.html").read_text(), "index.html", REPLAY_TAG),
        "projet.html": _retag((src / "projet.html").read_text(), "projet.html", STATIC_TAG),
    }
    for name, html in pages.items():
        (out / name).write_text(html)
        written.append(out / name)
    for name in (SESSION, RESULTS):
        shutil.copyfile(src / name, out / name)
        written.append(out / name)
    return sorted(written)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sortie", type=Path, default=OUT)
    args = ap.parse_args()
    for path in build(args.sortie):
        print(f"{path.stat().st_size:>8} o  {path}")


if __name__ == "__main__":
    main()
