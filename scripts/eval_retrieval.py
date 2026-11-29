"""Score document retrieval against a known-answer set (Phase 7.9).

The question set lives beside this script: `scripts/eval/questions.json` names a
question and the document that holds its answer, and `scripts/eval/corpus/`
holds those documents as plain text. The score is the share of questions whose
answer document appears in the top passages returned for it.

Plain text is deliberate. The upload path (PDF and DOCX parsing) is covered by
its own tests; what is measured here is retrieval, and a text corpus keeps that
measurement independent of the parser.

Run it with the offline embedder for a reproducible number, or with Ollama to
measure the model this machine actually answers with:

    uv run python scripts/eval_retrieval.py
    uv run python scripts/eval_retrieval.py --provider ollama

`--provider ollama` prefers `nomic-embed-text` but falls back to the library
embedder if Ollama is stopped, so the evaluation still produces a score instead
of a traceback. The printed line names the engine that actually served it.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SET = Path(__file__).resolve().parent / "eval"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@dataclass(frozen=True)
class Result:
    question: str
    expected: str
    found: list[str]
    passed: bool


def build_embedder(provider: str, model: str) -> object:
    from memory import FallbackEmbedder, HashingEmbedder, OllamaEmbedder

    if provider == "hashing":
        return HashingEmbedder()
    # Prefer the local model, but never depend on it: a stopped Ollama degrades
    # to the library embedder and the score is still measured and named.
    return FallbackEmbedder(OllamaEmbedder("http://127.0.0.1:11434", model), HashingEmbedder())


async def score(
    fixture: Path,
    embedder: object,
    *,
    top: int = 4,
    min_score: float = 0.2,
) -> tuple[list[Result], float]:
    """Ingest the corpus, ask every question, and return the rows and the score."""
    from memory import DocumentService
    from skylar_api.db import Database

    questions = json.loads((fixture / "questions.json").read_text(encoding="utf-8"))
    corpus = fixture / "corpus"
    with tempfile.TemporaryDirectory() as folder:
        database = Database(f"sqlite+aiosqlite:///{(Path(folder) / 'eval.db').as_posix()}")
        await database.create_schema()
        try:
            service = DocumentService(database, embedder)  # type: ignore[arg-type]
            for path in sorted(corpus.glob("*.txt")):
                await service.ingest_text(path.name, path.read_text(encoding="utf-8"))
            results: list[Result] = []
            for item in questions["questions"]:
                hits = await service.search(
                    item["question"], limit=top, min_score=min_score, token_budget=10_000
                )
                names = [hit.document for hit in hits]
                results.append(
                    Result(
                        question=item["question"],
                        expected=item["document"],
                        found=names,
                        passed=item["document"] in names,
                    )
                )
        finally:
            await database.dispose()

    passed = sum(1 for result in results if result.passed)
    return results, passed / len(results) if results else 0.0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, default=DEFAULT_SET)
    parser.add_argument("--provider", choices=("hashing", "ollama"), default="hashing")
    parser.add_argument("--model", default="nomic-embed-text")
    parser.add_argument("--top", type=int, default=4)
    args = parser.parse_args(argv)

    target = float(
        json.loads((args.fixture / "questions.json").read_text(encoding="utf-8")).get("target", 0.8)
    )
    embedder = build_embedder(args.provider, args.model)
    results, reached = asyncio.run(score(args.fixture, embedder, top=args.top))
    engine = getattr(embedder, "name", args.provider)
    degraded = bool(getattr(embedder, "degraded", False))

    for result in results:
        mark = "ok  " if result.passed else "MISS"
        found = ", ".join(result.found) or "nothing"
        print(f"{mark} {result.question}")
        if not result.passed:
            print(f"     expected {result.expected}, got {found}")

    passed = sum(1 for result in results if result.passed)
    print(
        f"\n{passed}/{len(results)} questions, retrieval score {reached:.0%}, "
        f"target {target:.0%}, embedder {engine}"
    )
    if degraded:
        print(f"ollama was unavailable, so this score is from {engine}: {embedder.reason}")
    if reached < target:
        print("below target: the passages that answer a question are not being found")
        return 1
    print("target met")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
