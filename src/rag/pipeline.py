"""RAG pipeline — index a frozen corpus, retrieve grounded citations (spec §6).

Ties an :class:`Embedder` to a :class:`VectorStore`. ``retrieve`` returns the
domain :class:`RagCitation` objects that get injected into agent prompts (Config C).
"""

from __future__ import annotations

from collections import Counter

import structlog

from src.models.agent_response import RagCitation
from src.rag.corpus import Document, chunk_corpus, load_corpus
from src.rag.embedder import Embedder, HashEmbedder
from src.rag.reranker import Reranker
from src.rag.store import SearchHit, VectorStore

logger = structlog.get_logger(__name__)

# Longest passage injected in a prompt: a whole chunk, never cut mid-sentence.
_MAX_EXCERPT_CHARS = 480


def _spread(hits: list[SearchHit], top_k: int, per_document: int) -> list[SearchHit]:
    """Top-k hits with at most ``per_document`` per report, completed with the next best
    ones if there are not enough reports. Keeps one long report from filling the prompt."""
    kept: list[SearchHit] = []
    spare: list[SearchHit] = []
    seen: Counter[str] = Counter()
    for hit in hits:
        full = seen[hit.doc_id] >= per_document
        (spare if full else kept).append(hit)
        seen[hit.doc_id] += 1
    return (kept + spare)[:top_k]


class RagPipeline:
    def __init__(
        self,
        embedder: Embedder,
        store: VectorStore,
        reranker: Reranker | None = None,
        *,
        candidate_multiplier: int = 4,
        per_document: int = 3,
    ) -> None:
        self._embedder = embedder
        self._store = store
        self._reranker = reranker
        self._candidate_multiplier = max(1, candidate_multiplier)
        self._per_document = max(1, per_document)

    @classmethod
    def build(
        cls,
        *,
        embedder: Embedder | None = None,
        reranker: Reranker | None = None,
        qdrant_url: str | None = None,
        collection: str = "media_corpus",
        per_document: int = 3,
    ) -> RagPipeline:
        """Wire a pipeline. Defaults to the offline HashEmbedder + in-memory Qdrant
        and no reranking; pass ``qdrant_url`` for the container and ``reranker`` to
        enable the 3rd RAG layer."""
        embedder = embedder or HashEmbedder()
        store = (
            VectorStore.from_url(qdrant_url, collection=collection, dim=embedder.dim)
            if qdrant_url
            else VectorStore.in_memory(collection=collection, dim=embedder.dim)
        )
        return cls(embedder, store, reranker, per_document=per_document)

    def index_corpus(self, docs: list[Document] | None = None) -> int:
        """(Re)build the index from documents (default: the frozen ``data/corpus``)."""
        docs = docs if docs is not None else load_corpus()
        chunks = chunk_corpus(docs)
        self._store.ensure_collection()
        vectors = self._embedder.embed([c.text for c in chunks])
        count = self._store.index(chunks, vectors)
        logger.info("rag_indexed", documents=len(docs), chunks=count)
        return count

    def retrieve(
        self, query: str, *, top_k: int = 5, topic: str | None = None
    ) -> list[RagCitation]:
        """Return the top-k grounding citations for a query, with their URL and page.

        A wider candidate set is fetched by vector similarity, reordered by the reranker
        if there is one, then limited to a few passages per report. ``topic`` restricts
        the search to the reports filed under that bill.
        """
        if not query.strip():
            return []
        query_vector = self._embedder.embed([query])[0]
        fetch = top_k * self._candidate_multiplier
        hits = self._store.search(query_vector, top_k=fetch, topic=topic)
        if self._reranker:
            hits = self._reranker.rerank(query, hits, top_k=len(hits))
        hits = _spread(hits, top_k, self._per_document)
        return [
            RagCitation(
                source=(f"{hit.source} — {hit.title}" if hit.title else hit.source)
                + (f", p. {hit.page}" if hit.page else ""),
                excerpt=hit.text[:_MAX_EXCERPT_CHARS].strip(),
                url=f"{hit.url}#page={hit.page}" if hit.url and hit.page else hit.url,
            )
            for hit in hits
            if hit.text.strip()
        ]
