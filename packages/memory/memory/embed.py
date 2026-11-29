"""Turning text into vectors, with a local model and an offline stand-in.

Embeddings are what make "remember that..." searchable by meaning instead of by
substring, and the plan keeps them local so documents never leave the machine.
Ollama serves `nomic-embed-text` on the machine already; the hashing embedder is
the same interface without a model, used by tests and as a fallback so a stopped
Ollama degrades search instead of breaking chat. `FallbackEmbedder` pairs the two
for callers that want one continuous run, such as the retrieval evaluation.
"""

from __future__ import annotations

import hashlib
import logging
import re
from collections.abc import Sequence
from typing import Any, Protocol

import httpx

__all__ = [
    "EMBEDDING_DIM",
    "Embedder",
    "EmbeddingError",
    "FallbackEmbedder",
    "HashingEmbedder",
    "OllamaEmbedder",
    "cosine",
]

log = logging.getLogger("skylar.memory")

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


class FallbackEmbedder:
    """A model-backed embedder that degrades to a library one instead of failing.

    Retrieval must keep answering when Ollama is stopped, and a caller such as the
    retrieval evaluation should report one honest score rather than a traceback or
    a silent words-only run. The first failure switches the whole run to
    `fallback` and stays there: mixing two vector spaces inside one index would
    make cosine scores meaningless. `degraded` and `reason` say what happened, so
    the score can name the engine that actually produced it.
    """

    def __init__(self, primary: Embedder, fallback: Embedder | None = None) -> None:
        self.primary = primary
        self.fallback = fallback if fallback is not None else HashingEmbedder()
        self._degraded = False
        self._reason = ""

    @property
    def name(self) -> str:
        """The embedder serving calls now, not the one that was asked for."""
        return self.fallback.name if self._degraded else self.primary.name

    @property
    def degraded(self) -> bool:
        return self._degraded

    @property
    def reason(self) -> str:
        return self._reason

    async def embed(self, texts: Sequence[str]) -> list[list[float]]:
        if not self._degraded:
            try:
                return await self.primary.embed(texts)
            except EmbeddingError as error:
                self._degraded = True
                self._reason = str(error)
                log.warning(
                    "the embedding model %r is unavailable, using %r: %s",
                    self.primary.name,
                    self.fallback.name,
                    error,
                )
        return await self.fallback.embed(texts)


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
