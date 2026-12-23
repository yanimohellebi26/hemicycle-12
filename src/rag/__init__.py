"""3-layer RAG pipeline — embedding, Qdrant, retrieval (spec §6).

The pipeline and the store are imported on first use: they need ``qdrant-client``, which
a session without documents does not.
"""

from typing import TYPE_CHECKING

from src.rag.corpus import Chunk, Document, Excerpt, chunk_corpus, chunk_document, load_corpus
from src.rag.embedder import Embedder, FastEmbedEmbedder, HashEmbedder
from src.rag.grounding import ground_citations

if TYPE_CHECKING:
    from src.rag.pipeline import RagPipeline
    from src.rag.reranker import CohereReranker, Reranker
    from src.rag.store import SearchHit, VectorStore

__all__ = [
    "Chunk",
    "CohereReranker",
    "Document",
    "Embedder",
    "Excerpt",
    "FastEmbedEmbedder",
    "HashEmbedder",
    "RagPipeline",
    "Reranker",
    "SearchHit",
    "VectorStore",
    "chunk_corpus",
    "chunk_document",
    "ground_citations",
    "load_corpus",
]

_LAZY = {
    "RagPipeline": "src.rag.pipeline",
    "CohereReranker": "src.rag.reranker",
    "Reranker": "src.rag.reranker",
    "SearchHit": "src.rag.store",
    "VectorStore": "src.rag.store",
}


def __getattr__(name: str):
    if name in _LAZY:
        from importlib import import_module

        return getattr(import_module(_LAZY[name]), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
