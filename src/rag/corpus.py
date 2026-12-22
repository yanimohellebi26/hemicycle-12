"""Frozen corpus: load sourced excerpts and chunk them for indexing.

One Markdown file per public report. The frontmatter says where the text comes
from, the body holds verbatim excerpts, each under the PDF page it was copied from::

    ---
    source: Conseil d'orientation des retraites (COR)
    title: Rapport annuel, juin 2026
    date: 2026-06-11
    url: https://www.cor-retraites.fr/.../rapport.pdf
    consulte_le: 2026-12-22
    sha256: <empreinte du PDF consulte>
    topics: [L1]
    ---
    ## p. 27

    Verbatim text of the report. [...] marks a cut inside an excerpt.

``p. N`` is the page of the PDF file (what ``url#page=N`` opens), not the printed
folio. ``scripts/verify_corpus.py`` downloads each source and checks that every
excerpt is on its page. A file without ``## p. N`` headings is still loaded as
free text (tests, scraped media): its citations then carry no page.

For Config C the corpus is *frozen* (committed under ``data/corpus/``); live
scraping (Phase 1) can later write into the same directory.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field

CORPUS_DIR = Path(__file__).resolve().parents[2] / "data" / "corpus"

_PAGE_HEADING = re.compile(r"^## p\. (\d+)[ \t]*$", re.MULTILINE)


class Excerpt(BaseModel):
    """A verbatim passage and the PDF page it comes from."""

    model_config = ConfigDict(frozen=True)

    page: int = Field(..., ge=1)
    text: str = Field(..., min_length=1)


class Document(BaseModel):
    model_config = ConfigDict(frozen=True)

    doc_id: str
    source: str
    title: str
    text: str = Field(..., min_length=1)
    date: str | None = None
    topics: tuple[str, ...] = Field(default_factory=tuple)
    url: str | None = None
    consulted_on: str | None = None
    sha256: str | None = None
    excerpts: tuple[Excerpt, ...] = Field(default_factory=tuple)


class Chunk(BaseModel):
    model_config = ConfigDict(frozen=True)

    chunk_id: str
    doc_id: str
    source: str
    title: str
    text: str
    topics: tuple[str, ...] = Field(default_factory=tuple)
    url: str | None = None
    page: int | None = None


def parse_excerpts(body: str) -> tuple[Excerpt, ...]:
    """Split a body on its ``## p. N`` headings. No heading -> no excerpts."""
    parts = _PAGE_HEADING.split(body)
    # split() with one group: [before, page, text, page, text, ...]
    return tuple(
        Excerpt(page=int(page), text=" ".join(text.split()))
        for page, text in zip(parts[1::2], parts[2::2], strict=True)
        if text.strip()
    )


def _parse_frontmatter(raw: str) -> tuple[dict, str]:
    """Split ``---`` frontmatter from the body. Missing frontmatter -> ({}, raw)."""
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            meta = yaml.safe_load(parts[1]) or {}
            return meta, parts[2].strip()
    return {}, raw.strip()


def load_corpus(directory: Path | None = None) -> list[Document]:
    """Load every ``*.md`` document in ``directory`` (default ``data/corpus``)."""
    directory = directory or CORPUS_DIR
    if not directory.exists():
        raise FileNotFoundError(f"corpus directory not found: {directory}")
    documents: list[Document] = []
    for path in sorted(directory.glob("*.md")):
        meta, body = _parse_frontmatter(path.read_text(encoding="utf-8"))
        if not body:
            continue
        documents.append(
            Document(
                doc_id=path.stem,
                source=str(meta.get("source", path.stem)),
                title=str(meta.get("title", path.stem)),
                text=body,
                date=str(meta["date"]) if meta.get("date") else None,
                topics=tuple(meta.get("topics", []) or ()),
                url=meta.get("url"),
                consulted_on=str(meta["consulte_le"]) if meta.get("consulte_le") else None,
                sha256=meta.get("sha256"),
                excerpts=parse_excerpts(body),
            )
        )
    return documents


def _windows(text: str, max_chars: int, overlap: int) -> list[str]:
    """Overlapping character windows, cut on whitespace when possible."""
    pieces: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        # Prefer to break on whitespace so words aren't split mid-token.
        if end < len(text):
            space = text.rfind(" ", start + max_chars - overlap, end)
            if space > start:
                end = space
        piece = text[start:end].strip()
        if piece:
            pieces.append(piece)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return pieces


def chunk_document(doc: Document, *, max_chars: int = 480, overlap: int = 80) -> list[Chunk]:
    """Chunks of a document: one per excerpt (split if longer than ``max_chars``), so that
    a chunk never mixes two pages; overlapping windows for a document without excerpts."""
    if overlap >= max_chars:
        raise ValueError("overlap must be smaller than max_chars")
    passages = [(e.page, e.text) for e in doc.excerpts] or [(None, doc.text)]
    pieces = [
        (page, piece) for page, text in passages for piece in _windows(text, max_chars, overlap)
    ]
    return [
        Chunk(
            chunk_id=f"{doc.doc_id}:{index}",
            doc_id=doc.doc_id,
            source=doc.source,
            title=doc.title,
            text=piece,
            topics=doc.topics,
            url=doc.url,
            page=page,
        )
        for index, (page, piece) in enumerate(pieces)
    ]


def chunk_corpus(docs: list[Document], **kwargs) -> list[Chunk]:
    return [chunk for doc in docs for chunk in chunk_document(doc, **kwargs)]
