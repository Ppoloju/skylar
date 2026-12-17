"""Compare dense-only, lexical-only and hybrid retrieval (memory and documents).

The Phase 7.9 evaluation checks that the right document is found. This script
checks what the hybrid change (ADR-016: BM25 plus cosine, fused with Reciprocal
Rank Fusion) adds against each half alone. It scores two fixtures with the same
answer-bearing passage rule:

- memories: `scripts/eval/memories.json`, saved facts with distractors that
  repeat the query's words but do not hold the answer;
- documents: `scripts/eval/corpus/` with `scripts/eval/questions.json`.

For each method and fixture it prints top-1 accuracy, hit@4, mean reciprocal
rank (MRR) and how often the expected answer text is in a returned passage.

    uv run python scripts/eval_memory.py
    uv run python scripts/eval_memory.py --provider ollama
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
EVAL_DIR = Path(__file__).resolve().parent / "eval"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from memory import DocumentService, MemoryService  # noqa: E402
from memory.embed import cosine  # noqa: E402
from memory.retrieval import bm25, hybrid_order  # noqa: E402
from scripts.eval_retrieval import build_embedder  # noqa: E402
from skylar_api.db import Database  # noqa: E402

METHODS = ("dense-only", "lexical-only", "hybrid")


@dataclass
class Candidate:
    key: str
    text: str
    vector: list[float]


@dataclass(frozen=True)
class Question:
    question: str
    expected: str
    answer: str


def rank_dense(candidates: list[Candidate], vector: list[float], *, min_score: float) -> list[str]:
    scored = [
        (candidate.key, cosine(vector, candidate.vector))
        for candidate in candidates
        if candidate.vector and vector
    ]
    kept = [(key, score) for key, score in scored if score >= min_score]
    kept.sort(key=lambda item: -item[1])
    return [key for key, _ in kept]


def rank_lexical(candidates: list[Candidate], query: str) -> list[str]:
    scores = bm25([candidate.text for candidate in candidates], query)
    pairs = [
        (candidate.key, score)
        for candidate, score in zip(candidates, scores, strict=False)
        if score > 0
    ]
    pairs.sort(key=lambda item: -item[1])
    return [key for key, _ in pairs]


def rank_hybrid(
    candidates: list[Candidate], query: str, vector: list[float], *, min_score: float
) -> list[str]:
    ordered = hybrid_order(
        [(candidate, candidate.vector) for candidate in candidates],
        query,
        vector,
        text_of=lambda candidate: candidate.text,
        min_score=min_score,
        limit=len(candidates),
    )
    return [candidate.key for candidate, _ in ordered]


def score(
    questions: list[Question], rankings: list[list[str]], texts: dict[str, str], *, top: int = 4
) -> dict[str, float]:
    top1 = hits = answers = 0
    reciprocal = 0.0
    for question, ranking in zip(questions, rankings, strict=False):
        if ranking and ranking[0] == question.expected:
            top1 += 1
        if question.expected in ranking[:top]:
            hits += 1
        if question.expected in ranking:
            reciprocal += 1 / (ranking.index(question.expected) + 1)
        wanted = question.answer.casefold()
        if any(wanted in texts.get(key, "").casefold() for key in ranking[:top] if key in texts):
            answers += 1
    count = len(questions) or 1
    return {
        "questions": len(questions),
        "top1": round(top1 / count, 4),
        "hit_at_4": round(hits / count, 4),
        "mrr": round(reciprocal / count, 4),
        "answer_rate": round(answers / count, 4),
    }


async def evaluate_memories(embedder: object) -> list[dict[str, object]]:
    fixture = json.loads((EVAL_DIR / "memories.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as folder:
        database = Database(f"sqlite+aiosqlite:///{(Path(folder) / 'memory.db').as_posix()}")
        await database.create_schema()
        try:
            service = MemoryService(database, embedder)  # type: ignore[arg-type]
            for item in fixture["items"]:
                await service.remember(item["text"], scope="user")
            rows = await database.memory_vectors(scopes=("user",), status="active")
            by_text = {entry.text: entry.id for entry, _ in rows}
            texts = {entry.id: entry.text for entry, _ in rows}
            logical_to_db = {item["id"]: by_text[item["text"]] for item in fixture["items"]}
            questions = [
                Question(item["question"], logical_to_db[item["expected"]], item["answer"])
                for item in fixture["questions"]
            ]
            candidates = [
                Candidate(by_text[entry.text], entry.text, vector) for entry, vector in rows
            ]
            results: list[dict[str, object]] = []
            for method in METHODS:
                rankings: list[list[str]] = []
                for question in questions:
                    try:
                        vector = (await embedder.embed([question.question]))[0]  # type: ignore[attr-defined]
                    except Exception:
                        vector = []
                    if method == "dense-only":
                        ranking = rank_dense(candidates, vector, min_score=0.1)
                    elif method == "lexical-only":
                        ranking = rank_lexical(candidates, question.question)
                    else:
                        ranking = rank_hybrid(candidates, question.question, vector, min_score=0.1)
                    rankings.append(ranking)
                results.append(
                    {"fixture": "memories", "method": method, **score(questions, rankings, texts)}
                )
            return results
        finally:
            await database.dispose()


async def evaluate_documents(embedder: object) -> list[dict[str, object]]:
    fixture = json.loads((EVAL_DIR / "questions.json").read_text(encoding="utf-8"))
    questions = [
        Question(item["question"], item["document"], item["answer"])
        for item in fixture["questions"]
    ]
    corpus = EVAL_DIR / "corpus"
    with tempfile.TemporaryDirectory() as folder:
        database = Database(f"sqlite+aiosqlite:///{(Path(folder) / 'docs.db').as_posix()}")
        await database.create_schema()
        try:
            service = DocumentService(database, embedder)  # type: ignore[arg-type]
            for path in sorted(corpus.glob("*.txt")):
                await service.ingest_text(path.name, path.read_text(encoding="utf-8"))
            rows = await database.chunk_vectors()
            # One passage per document in this small corpus; keep every chunk keyed.
            candidates: list[Candidate] = []
            texts: dict[str, str] = {}
            for chunk, vector in rows:
                key = f"{chunk.document}#{chunk.index}"
                candidates.append(Candidate(key, chunk.text, vector))
                texts[key] = chunk.text
            results: list[dict[str, object]] = []
            for method in METHODS:
                rankings: list[list[str]] = []
                for question in questions:
                    try:
                        vector = (await embedder.embed([question.question]))[0]  # type: ignore[attr-defined]
                    except Exception:
                        vector = []
                    if method == "dense-only":
                        ranking = rank_dense(candidates, vector, min_score=0.2)
                    elif method == "lexical-only":
                        ranking = rank_lexical(candidates, question.question)
                    else:
                        ranking = rank_hybrid(candidates, question.question, vector, min_score=0.2)
                    # Reduce passage keys to document names for the expected-document check.
                    rankings.append([key.split("#", 1)[0] for key in ranking])
                results.append(
                    {
                        "fixture": "documents",
                        "method": method,
                        **score(
                            questions,
                            rankings,
                            {
                                name: " ".join(
                                    v for k, v in texts.items() if k.startswith(name + "#")
                                )
                                for name in texts and {k.split("#", 1)[0] for k in texts}
                            },
                        ),
                    }
                )
            return results
        finally:
            await database.dispose()


def print_table(rows: list[dict[str, object]]) -> None:
    print(f"{'fixture':<10} {'method':<13} {'top1':>6} {'hit@4':>6} {'MRR':>6} {'answer':>7}")
    for row in rows:
        print(
            f"{row['fixture']:<10} {row['method']:<13} "
            f"{float(row['top1']):>6.0%} {float(row['hit_at_4']):>6.0%} "
            f"{float(row['mrr']):>6.3f} {float(row['answer_rate']):>7.0%}"
        )


async def run(provider: str, model: str) -> list[dict[str, object]]:
    embedder = build_embedder(provider, model)
    rows = await evaluate_memories(embedder)
    rows += await evaluate_documents(embedder)
    for row in rows:
        row["embedder"] = getattr(embedder, "name", provider)
    print(f"embedder: {getattr(embedder, 'name', provider)}")
    if getattr(embedder, "degraded", False):
        print(f"ollama was unavailable, so this used {embedder.name}: {embedder.reason}")
    print_table(rows)
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("hashing", "ollama"), default="hashing")
    parser.add_argument("--model", default="nomic-embed-text")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    rows = asyncio.run(run(args.provider, args.model))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
        print(f"written to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
