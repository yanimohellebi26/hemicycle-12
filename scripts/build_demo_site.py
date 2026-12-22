"""Construit le site statique de démonstration, sans API ni clé.

    python3 -m scripts.build_demo_site               # -> dist/hemicycle-12/

Le site réunit :

- la présentation du projet (``site/index.html``, polices, images, page 404, ``robots.txt``
  et ``sitemap.xml`` de ``site/``) ;
- la séance rejouée (``frontend/index.html`` forcée en relecture, publiée sous
  ``seance.html``) et les deux séances enregistrées par ``scripts/record_demo.py`` : un
  seul modèle (configuration A), douze modèles et documents (configuration C) ;
- le tableau de bord en mode statique (``frontend/projet.html`` -> ``projet.html``) :
  l'onglet Résultats et la figure des foyers (``frontend/resultats_societe.json``).
  Les autres onglets lisent les passes locales de ``runs/``, qui ne sont pas publiées.

Vercel lance cette commande à chaque push (``vercel.json``). Bibliothèque standard
seulement : la construction n'installe aucune dépendance.
"""

from __future__ import annotations

import argparse
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
SITE = ROOT / "site"
OUT = ROOT / "dist" / "hemicycle-12"
SESSION = "seance-demo.json"
MIXED_SESSION = "seance-heterogene.json"
RESULTS = "resultats_societe.json"
HTML_TAG = '<html lang="fr">'
REPLAY_TAG = '<html lang="fr" data-mode="relecture">'
STATIC_TAG = '<html lang="fr" data-mode="statique">'
SITE_URL = "https://hemicycle-12.vercel.app"
# Aperçu de partage des deux pages produites ici (la présentation a le sien dans site/).
SHARE = {
    "seance.html": (
        "Hémicycle 12 : séance rejouée",
        "Douze agents LLM débattent du projet de loi L1 et le votent, tour après tour. "
        "Deux séances réelles de décembre 2026, rejouées sans clé ni appel de modèle.",
    ),
    "projet.html": (
        "Hémicycle 12 : résultats de recherche",
        "Que simulent les LLM de l'électorat français ? Résultats des pilotes : biais "
        "politiques, imputation, crédulité, influence des proches.",
    ),
}


def _retag(html: str, name: str, tag: str) -> str:
    if html.count(HTML_TAG) != 1:
        raise SystemExit(f"{name} : balise {HTML_TAG!r} introuvable ou répétée")
    return html.replace(HTML_TAG, tag)


def _share(html: str, name: str) -> str:
    """Ajoute avant ``</head>`` l'URL canonique et les balises d'aperçu de partage."""
    if html.count("</head>") != 1:
        raise SystemExit(f"{name} : balise </head> introuvable ou répétée")
    title, desc = (escape(x, quote=True) for x in SHARE[name])
    url = f"{SITE_URL}/{name}"
    tags = [f'<link rel="canonical" href="{url}">']
    if 'name="description"' not in html:
        tags.append(f'<meta name="description" content="{desc}">')
    tags += [
        '<meta property="og:type" content="website">',
        '<meta property="og:locale" content="fr_FR">',
        '<meta property="og:site_name" content="Hémicycle 12">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:title" content="{title}">',
        f'<meta property="og:description" content="{desc}">',
        f'<meta property="og:image" content="{SITE_URL}/og.png">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    return html.replace("</head>", "".join(t + "\n" for t in tags) + "</head>")


def build(out: Path = OUT, src: Path = FRONTEND, site: Path = SITE) -> list[Path]:
    """Écrit le site dans ``out`` et renvoie les fichiers écrits, triés."""
    for needed in (src / SESSION, src / MIXED_SESSION, src / RESULTS, site / "index.html"):
        if not needed.exists():
            hint = " : lancer d'abord scripts/record_demo.py" if needed.name in (SESSION, MIXED_SESSION) else ""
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
        (out / name).write_text(_share(html, name))
        written.append(out / name)
    for name in (SESSION, MIXED_SESSION, RESULTS):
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
