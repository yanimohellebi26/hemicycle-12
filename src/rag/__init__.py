"""3-layer RAG pipeline — embedding, Qdrant, retrieval (spec §6)."""

from src.rag.corpus import Chunk, Document, Excerpt, chunk_corpus, chunk_document, load_corpus
from src.rag.embedder import Embedder, FastEmbedEmbedder, HashEmbedder
from src.rag.grounding import ground_citations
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
