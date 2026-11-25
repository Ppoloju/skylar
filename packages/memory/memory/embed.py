"""Turning text into vectors, with a local model and an offline stand-in.

Embeddings are what make "remember that..." searchable by meaning instead of by
substring, and the plan keeps them local so documents never leave the machine.
Ollama serves `nomic-embed-text` on the machine already; the hashing embedder is
the same interface without a model, used by tests and as a fallback so a stopped
Ollama degrades search instead of breaking chat.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Sequence
from typing import Any, Protocol

import httpx

__all__ = [
    "EMBEDDING_DIM",
    "Embedder",
    "EmbeddingError",
    "HashingEmbedder",
    "OllamaEmbedder",
    "cosine",
]

# One dimension for every embedder, because the column has one width. It is
# `nomic-embed-text`'s size, so switching models does not need a migration.
EMBEDDING_DIM = 768

_WORD = re.compile(r"[a-z0-9']+")


class EmbeddingError(RuntimeError):
    """The embedding model could not be reached or answered with garbage."""


class Embedder(Protocol):
    """Anything that turns texts into vectors, in the same order."""

    name: str

    async def embed(self, texts: Sequence[str]) -> list[list[float]]:  # pragma: no cover
        """One vector per input text."""
        ...


class HashingEmbedder:
    """A deterministic bag of words, hashed into `dim` dimensions.

    Not a semantic model: it only knows that two texts share words. That is
    enough for the tests, and it is honest about being a fallback — related
    wording still scores far above unrelated wording.
    """

    name = "hashing"

    def __init__(self, dim: int = EMBEDDING_DIM) -> None:
        self.dim = dim

    async def embed(self, texts: Sequence[str]) -> list[list[float]]:
        return [self._one(text) for text in texts]

    def _one(self, text: str) -> list[float]:
        vector = [0.0] * self.dim
        for token in _WORD.findall(text.lower()):
            digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
            index = int.from_bytes(digest[:4], "big") % self.dim
            vector[index] += 1.0 if digest[4] & 1 else -1.0
        norm = sum(value * value for value in vector) ** 0.5
        if norm == 0.0:
            return vector
        return [value / norm for value in vector]


class OllamaEmbedder:
    """`POST /api/embed` on the Ollama already running on this machine."""

    name = "ollama"

    def __init__(
        self,
        base_url: str,
        model: str,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
        timeout_s: float = 30.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._transport = transport
        self._timeout = timeout_s

    async def embed(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        payload: dict[str, Any] = {"model": self.model, "input": list(texts)}
        try:
            async with httpx.AsyncClient(
                base_url=self.base_url,
                transport=self._transport,
                timeout=self._timeout,
            ) as client:
                response = await client.post("/api/embed", json=payload)
                response.raise_for_status()
                body = response.json()
        except (httpx.HTTPError, ValueError) as error:
            raise EmbeddingError(
                f"the embedding model {self.model!r} did not answer: {error}"
            ) from error

        vectors = body.get("embeddings")
        if not isinstance(vectors, list) or len(vectors) != len(texts):
            raise EmbeddingError("the embedding model returned the wrong number of vectors")
        result: list[list[float]] = []
        for vector in vectors:
            if not isinstance(vector, list) or not vector:
                raise EmbeddingError("the embedding model returned an empty vector")
            result.append([float(value) for value in vector])
        return result


def cosine(left: Sequence[float], right: Sequence[float]) -> float:
    """Cosine similarity in [-1, 1]; 0.0 when either side is all zeros or empty."""
    if not left or not right or len(left) != len(right):
        return 0.0
    dot = 0.0
    left_norm = 0.0
    right_norm = 0.0
    for a, b in zip(left, right, strict=True):
        dot += a * b
        left_norm += a * a
        right_norm += b * b
    if left_norm == 0.0 or right_norm == 0.0:
        return 0.0
    return float(dot / (left_norm**0.5 * right_norm**0.5))
