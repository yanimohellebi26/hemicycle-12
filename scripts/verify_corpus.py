"""Vérifie que chaque extrait de ``data/corpus`` figure mot pour mot dans sa source.

Pour chaque fiche : télécharge le PDF de ``url`` (une seule fois, dans
``data/corpus_sources/``, hors dépôt), contrôle son empreinte ``sha256``, puis cherche
chaque extrait sur la page annoncée (``pdftotext``, paquet poppler-utils).

    uv run python -m scripts.verify_corpus                 # toutes les fiches
    uv run python -m scripts.verify_corpus cor_*           # certaines fiches
    uv run python -m scripts.verify_corpus --retelecharger # l'URL répond-elle encore ?

La comparaison ignore ce que l'extraction d'un PDF ne conserve pas : espaces, tirets et
césures, apostrophes et guillemets typographiques, ligatures. Lettres, accents et
chiffres doivent être identiques. ``[...]`` marque une coupe : les morceaux doivent se
suivre dans l'ordre sur la même page. Code de sortie 1 à la première anomalie relevée.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import unicodedata
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from fnmatch import fnmatch
from pathlib import Path

import httpx
from src.rag.corpus import Document, load_corpus

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "corpus_sources"
_IGNORED = re.compile(r"[\s\-\u00ad\u2010-\u2015\u2212'\"\u2018\u2019\u201c\u201d«»\u200b]+")
_CUT = re.compile(r"\[(?:\.\.\.|…)\]")
_HEADERS = {"User-Agent": "Mozilla/5.0 (verification de citations)"}


def squash(text: str) -> str:
    """Texte réduit à ce qu'une extraction de PDF conserve (voir l'en-tête du module)."""
    return _IGNORED.sub("", unicodedata.normalize("NFKC", text))


def is_quoted(excerpt: str, page_text: str) -> bool:
    """Vrai si tous les morceaux de l'extrait se suivent dans le texte de la page."""
    haystack, position = squash(page_text), 0
    parts = [p for p in (squash(part) for part in _CUT.split(excerpt)) if p]
    for part in parts:
        found = haystack.find(part, position)
        if found < 0:
            return False
        position = found + len(part)
    return bool(parts)


def fetch(doc: Document, *, refresh: bool = False) -> Path:
    """PDF de la fiche, depuis le cache ou depuis son URL (qui doit répondre 200)."""
    path = CACHE / f"{doc.doc_id}.pdf"
    if refresh or not path.exists():
        response = httpx.get(doc.url, headers=_HEADERS, follow_redirects=True, timeout=60)
        response.raise_for_status()
        if not response.content.startswith(b"%PDF"):
            raise ValueError(f"{doc.url} ne renvoie pas un PDF")
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_bytes(response.content)
    return path


def page_text(pdf: Path, page: int) -> str:
    return subprocess.run(
        ["pdftotext", "-f", str(page), "-l", str(page), str(pdf), "-"],
        check=True, capture_output=True, text=True, timeout=60,
    ).stdout  # fmt: skip


def check(
    doc: Document, pdf: Path, read_page: Callable[[Path, int], str] = page_text
) -> list[str]:
    """Anomalies d'une fiche (liste vide : tout est retrouvé)."""
    problems = []
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if doc.sha256 != digest:
        problems.append(f"empreinte : fiche {doc.sha256}, document {digest}")
    if not doc.excerpts:
        problems.append("aucun extrait « ## p. N »")
    for excerpt in doc.excerpts:
        if not is_quoted(excerpt.text, read_page(pdf, excerpt.page)):
            problems.append(f"p. {excerpt.page} : introuvable, « {excerpt.text[:90]} »")
    return problems


def _verify(doc: Document, refresh: bool) -> list[str]:
    if not doc.url:
        return ["aucune URL"]
    try:
        return check(doc, fetch(doc, refresh=refresh))
    except (httpx.HTTPError, ValueError, subprocess.SubprocessError) as exc:
        return [f"{type(exc).__name__} : {exc}"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("fiches", nargs="*", help="motifs de noms de fiches (défaut : toutes)")
    ap.add_argument("--retelecharger", action="store_true", help="ignorer le cache local")
    args = ap.parse_args()

    docs = [
        d for d in load_corpus()
        if not args.fiches or any(fnmatch(d.doc_id, pattern) for pattern in args.fiches)
    ]  # fmt: skip
    if not docs:
        raise SystemExit("aucune fiche ne correspond")
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda d: _verify(d, args.retelecharger), docs))
    for doc, problems in zip(docs, results, strict=True):
        print(f"{'ECHEC' if problems else 'ok   '} {doc.doc_id} : {len(doc.excerpts)} extraits, {doc.url}")
        for problem in problems:
            print(f"        {problem}")
    failed = sum(map(bool, results))
    total = sum(len(d.excerpts) for d in docs)
    print(f"{len(docs)} fiches, {total} extraits, {failed} fiche(s) en échec")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
