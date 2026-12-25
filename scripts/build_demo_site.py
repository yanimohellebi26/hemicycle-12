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
  Les autres onglets lisent les passes locales de ``runs/``, qui ne sont pas publiées ;
- la version anglaise de la présentation et de la page des mesures (``en.html``,
  ``measure.html``), produite depuis les pages françaises et le dictionnaire
  ``site/en.json``. La construction échoue si une phrase française n'y est pas.

Vercel lance cette commande à chaque push (``vercel.json``). Bibliothèque standard
seulement : la construction n'installe aucune dépendance.
"""

from __future__ import annotations

import argparse
import json
import re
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
DICTIONARY = "en.json"
ENGLISH = {"index.html": "en.html", "mesure.html": "measure.html"}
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


# Ce qui trahit une phrase non traduite : une lettre accentuée ou un mot-outil français.
_FRENCH = re.compile(
    r"[àâçéèêëîïôùûœ«»]|\b(?:les?|la|des?|du|une?|est|sont|dans|pour|contre|avec|sur|par|aux?|qui|sans"
    r"|et|ou|chez|tours?|voir|lire|séance|commissaires?|citoyens?|personne|seule?|foyer)\b", re.I)
# Code et données où ces mots restent : valeurs de vote, clés, classes CSS, commentaires.
_CODE = re.compile(
    r"/\*.*?\*/|<!--.*?-->|<style.*?</style>|(?m:(?<![:\w\"])//[^\n]*$)|<a [^>]*lang=\"fr\"[^>]*>[^<]*</a>"
    r"|class=\"[^\"]*\"|(?:href|src|id|aria-labelledby|data-\w+|for)=\"[^\"]*\"|\b(?:pour|contre|foyer|personne|citoyens)\b(?=:|\)|\s*=|,\s*paires|\.map)"
    r"|[.\[(\"](?:pour|contre|foyer)[\"\]| |)]|--[\w-]+|\"h-sans\"|\$\{pour\}|=== \"propriétaire\"|\"arrêt\"|agents\? .*?/g|/, \| et .*?/", re.S)


def untranslated(html: str, names: list[str]) -> list[str]:
    """Lignes d'une page anglaise où il reste du français."""
    for name in names:
        html = html.replace(name, "")
    return [line.strip()[:160] for line in _CODE.sub(" ", html).splitlines() if _FRENCH.search(line)]


def translate(pages: dict[str, str], dictionary: dict) -> dict[str, str]:
    """Applique le dictionnaire : fragments exacts, puis textes entiers entre balises ou guillemets."""
    out, used = dict(pages), set()
    for old, new in sorted(dictionary["fragments"].items(), key=lambda kv: -len(kv[0])):
        for name, html in out.items():
            if old in html:
                used.add(old)
                out[name] = html.replace(old, new)
    for old, new in sorted(dictionary["textes"].items(), key=lambda kv: -len(kv[0])):
        between_tags = re.compile(r"(?<=>)(\s*)" + re.escape(old) + r"(?=\s*<)")
        for name, html in out.items():
            done = between_tags.sub(lambda m, new=new: m[1] + new, html)
            if " " in old:
                done = done.replace(f'"{old}"', f'"{new}"')
            if done != html:
                used.add(old)
            out[name] = done
    problems = [f"absent des pages françaises : {k[:120]}" for k in [*dictionary["fragments"], *dictionary["textes"]]
                if k not in used]
    for name, html in out.items():
        problems += [f"{name}, non traduit : {line}" for line in untranslated(html, dictionary["noms"])]
    if problems:
        raise SystemExit("Version anglaise, site/en.json à compléter :\n" + "\n".join(problems))
    return out


def build(out: Path = OUT, src: Path = FRONTEND, site: Path = SITE) -> list[Path]:
    """Écrit le site dans ``out`` et renvoie les fichiers écrits, triés."""
    for needed in (src / SESSION, src / MIXED_SESSION, src / RESULTS, site / "index.html"):
        if not needed.exists():
            hint = " : lancer d'abord scripts/record_demo.py" if needed.name in (SESSION, MIXED_SESSION) else ""
            raise SystemExit(f"{needed} absent{hint}")
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for path in sorted(p for p in site.rglob("*") if p.is_file() and p.name != DICTIONARY):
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
    if (site / DICTIONARY).exists():
        french = {name: (site / name).read_text() for name in ENGLISH}
        for name, html in translate(french, json.loads((site / DICTIONARY).read_text())).items():
            (out / ENGLISH[name]).write_text(html)
            written.append(out / ENGLISH[name])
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
