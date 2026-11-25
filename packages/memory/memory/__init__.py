"""SKYLAR memory: scoped memories, embeddings and retrieval.

Phase 7 builds this in two halves. This half is memory: scopes, the review rule
for shared writes, semantic recall with a hard prompt budget, and the edit and
delete paths the plan requires. Documents and cited answers (7.6 to 7.9) follow.

The rules live here; the SQL lives in `skylar_api.db`, which implements
`MemoryRepository`. See ``idea/07-agents-and-shared-memory.md``.
"""

from memory.embed import (
    EMBEDDING_DIM,
    Embedder,
    EmbeddingError,
    HashingEmbedder,
    OllamaEmbedder,
    cosine,
)
from memory.retrieval import block_for_prompt, fit_budget, rank
from memory.service import MemoryRepository, MemoryService, explicit_memory
from memory.types import (
    ACTIVE,
    ARCHIVED,
    PROPOSED,
    STATUSES,
    MemoryEntry,
    parse_scope,
)

__all__ = [
    "ACTIVE",
    "ARCHIVED",
    "EMBEDDING_DIM",
    "PROPOSED",
    "STATUSES",
    "Embedder",
    "EmbeddingError",
    "HashingEmbedder",
    "MemoryEntry",
    "MemoryRepository",
    "MemoryService",
    "OllamaEmbedder",
    "block_for_prompt",
    "cosine",
    "explicit_memory",
    "fit_budget",
    "parse_scope",
    "rank",
]

__version__ = "0.1.0"
