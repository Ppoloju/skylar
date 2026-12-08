"""SKYLAR memory: scoped memories, documents, embeddings and retrieval.

Phase 7 has two halves here. Memory is scoped entries with the review rule for
shared writes and semantic recall inside a hard prompt budget. Documents are
PDF and DOCX uploads, extracted into pages, cut into overlapping chunks and
searched to produce cited passages. Document text reaches a prompt only through
`core.untrusted.UntrustedText`, fenced and labelled as data.

The rules live here; the SQL lives in `skylar_api.db`, which implements
`MemoryRepository` and `DocumentRepository`. See
``idea/``.
"""

from memory.documents import (
    CHUNK_CHARS,
    CHUNK_OVERLAP,
    MAX_UPLOAD_BYTES,
    Chunk,
    Document,
    DocumentError,
    DocumentRepository,
    DocumentService,
    Page,
    chunk_pages,
    documents_block,
    extract_pages,
)
from memory.embed import (
    EMBEDDING_DIM,
    Embedder,
    EmbeddingError,
    FallbackEmbedder,
    HashingEmbedder,
    OllamaEmbedder,
    cosine,
)
from memory.retrieval import block_for_prompt, bm25, fit_budget, hybrid_order, hybrid_rank
from memory.service import MemoryRepository, MemoryService, explicit_memory
from memory.types import (
    ACTIVE,
    ARCHIVED,
    PROPOSED,
    STATUSES,
    MemoryEntry,
    parse_scope,
)
from memory.writes import MemoryWrite, plan_write, source_is_untrusted

__all__ = [
    "ACTIVE",
    "ARCHIVED",
    "CHUNK_CHARS",
    "CHUNK_OVERLAP",
    "EMBEDDING_DIM",
    "MAX_UPLOAD_BYTES",
    "PROPOSED",
    "STATUSES",
    "Chunk",
    "Document",
    "DocumentError",
    "DocumentRepository",
    "DocumentService",
    "Embedder",
    "EmbeddingError",
    "FallbackEmbedder",
    "HashingEmbedder",
    "MemoryEntry",
    "MemoryRepository",
    "MemoryService",
    "MemoryWrite",
    "OllamaEmbedder",
    "Page",
    "block_for_prompt",
    "bm25",
    "chunk_pages",
    "cosine",
    "documents_block",
    "explicit_memory",
    "extract_pages",
    "fit_budget",
    "hybrid_order",
    "hybrid_rank",
    "parse_scope",
    "plan_write",
    "source_is_untrusted",
]

__version__ = "0.1.0"
