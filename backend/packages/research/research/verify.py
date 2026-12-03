"""Phase 8.5: every claim is measured against the text it points at.

A small model answers fluently whether or not the sources back it, and it often
forgets its `[n]` markers entirely, so the answer on its own cannot be trusted.
This module splits the answer into claims, works out which sources each claim
says it rests on (every source when it says nothing), and checks the claim's
content words against those passages.

The check is lexical, not entailment. A claim whose words do not appear in its
source is flagged as unsupported; a claim that reuses a source's words can still
be wrong about them. That asymmetry is deliberate: on this laptop the
alternative is asking a 1B model to judge itself, and a deterministic, free
check that keeps its limits in writing is worth more than an expensive guess.
The flag therefore means "the sources do not appear to say this", never "this is
false".
"""

from __future__ import annotations

import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from core.untrusted import UntrustedText

__all__ = ["Claim", "cited_numbers", "split_claims", "verify_claims"]

# A claim shorter than this is a fragment ("It depends.") and is not checked:
# flagging one-word replies would bury the real warnings.
MIN_CLAIM_WORDS = 4
# The share of a claim's content words that must appear in one of its sources.
SUPPORT_RATIO = 0.6
_CITATION = re.compile(r"\[(\d{1,2})\]")
# A sentence ends before a capital, a digit or an opening quote; "2.5" does not.
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"\u201c(])")
_BULLET = re.compile(r"^\s*(?:[-*\u2022]|\d{1,2}[.)])\s+")
# A Markdown heading is structure, not a sentence: "## Key points" says nothing.
_HEADING = re.compile(r"^#{1,6}\s")
_WORD = re.compile(r"[a-z0-9]+")
# Function words say nothing about what a source claims, so they neither help
# nor hurt: without this list, "it was in the" would look like support.
_STOPWORDS = frozenset(
    (
        "a",
        "about",
        "after",
        "all",
        "also",
        "an",
        "and",
        "any",
        "are",
        "as",
        "at",
        "be",
        "been",
        "before",
        "but",
        "by",
        "can",
        "could",
        "did",
        "do",
        "does",
        "for",
        "from",
        "had",
        "has",
        "have",
        "how",
        "i",
        "if",
        "in",
        "into",
        "is",
        "it",
        "its",
        "just",
        "more",
        "most",
        "no",
        "not",
        "of",
        "on",
        "or",
        "other",
        "our",
        "out",
        "over",
        "said",
        "says",
        "should",
        "so",
        "some",
        "than",
        "that",
        "the",
        "their",
        "them",
        "then",
        "there",
        "these",
        "they",
        "this",
        "those",
        "to",
        "too",
        "under",
        "up",
        "was",
        "we",
        "were",
        "what",
        "when",
        "where",
        "which",
        "while",
        "who",
        "why",
        "will",
        "with",
        "would",
        "you",
        "your",
    )
)


class Sourced(Protocol):
    """The only two things a claim needs from a source."""

    @property
    def number(self) -> int: ...

    @property
    def text(self) -> UntrustedText: ...


@dataclass(frozen=True, slots=True)
class Claim:
    """One sentence of the answer, and whether its sources appear to say it."""

    text: str
    sources: tuple[int, ...] = ()
    supported: bool = True

    def to_dict(self) -> dict[str, object]:
        return {
            "text": self.text,
            "sources": list(self.sources),
            "supported": self.supported,
        }


def cited_numbers(text: str) -> tuple[int, ...]:
    """Every `[n]` marker in the text, in order, repeats included."""
    return tuple(int(number) for number in _CITATION.findall(text))


def split_claims(answer: str) -> list[str]:
    """The answer's checkable claims: bullets and sentences of a useful length.

    A line that ends in a colon introduces what follows ("Here are the key
    points:") and asserts nothing on its own, so it is not checked; the same
    goes for a Markdown heading. The 1B model writes both constantly, and
    flagging its section openers buried the sentences that did need a warning.
    """
    claims: list[str] = []
    for raw in answer.splitlines():
        line = _BULLET.sub("", raw).strip()
        # The app prints its own source list; a model-written header is not a claim.
        if not line or _HEADING.match(line) or line.casefold().rstrip(":") in {"source", "sources"}:
            continue
        if line.endswith(":"):
            continue
        for sentence in _SENTENCE_END.split(line):
            sentence = sentence.strip()
            if len(sentence.split()) >= MIN_CLAIM_WORDS:
                claims.append(sentence)
    return claims


def _content_words(text: str) -> tuple[str, ...]:
    """The words that carry meaning, each once, with citation markers gone."""
    words = {
        word
        for word in _WORD.findall(_CITATION.sub(" ", text).casefold())
        if word not in _STOPWORDS and (len(word) >= 3 or word.isdigit())
    }
    return tuple(sorted(words))


def _covered(word: str, pool: frozenset[str]) -> bool:
    """Whether a passage contains the word, allowing for a plural or a suffix.

    A number has to appear as written: "1953" is not "1950". A short word has to
    match whole, because the first four letters of "age" prove nothing.
    """
    if word.isdigit():
        return word in pool
    if len(word) < 4:
        return word in pool
    stem = word[:4]
    return any(candidate.startswith(stem) for candidate in pool if not candidate.isdigit())


def verify_claims(answer: str, sources: Sequence[Sourced]) -> tuple[Claim, ...]:
    """Check each claim against the source text it cites, or against all of them.

    A claim that cites `[2]` is judged only against source 2: a true sentence
    with the wrong number is still an unsupported citation, and that is exactly
    what a reader would be misled by.
    """
    pools = {source.number: source.text.words() for source in sources}
    claims: list[Claim] = []
    for text in split_claims(answer):
        cited = tuple(number for number in cited_numbers(text) if number in pools)
        checked = cited or tuple(pools)
        words = _content_words(text)
        if not words or not checked:
            # Nothing to weigh: a fragment, or an answer built from snippets with
            # no numbered source at all. Calling that unsupported would be noise.
            claims.append(Claim(text=text, sources=checked))
            continue
        need = min(len(words), max(2, math.ceil(SUPPORT_RATIO * len(words))))
        best = max(sum(_covered(word, pools[number]) for word in words) for number in checked)
        # A number is the easiest thing to get wrong and the most misleading, so
        # it is not averaged in with the rest: every figure must be in a source.
        missing_number = any(
            word.isdigit() and not any(_covered(word, pools[number]) for number in checked)
            for word in words
        )
        claims.append(
            Claim(text=text, sources=checked, supported=not missing_number and best >= need)
        )
    return tuple(claims)
