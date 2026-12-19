"""Measure the pure-Python hybrid scan at several corpus sizes.

ADR-027 records the trigger for enabling pgvector: revisit when active
memories plus document chunks reach 1,000 embedded rows, when retrieval p95
latency exceeds 100 ms on this laptop, or when the corpus moves to a shared
PostgreSQL server. Run from ``backend/``::

    uv run python scripts/retrieval_scan_bench.py
"""

from __future__ import annotations

import random
import time

from memory.retrieval import hybrid_order

ROWS = (100, 1_000, 5_000, 10_000)
DIMENSIONS = 768
TEXT = ("The quarterly report discusses budget, staffing and delivery dates. " * 15)[:900]
QUERY = "When is the budget report due?"


def main() -> None:
    random.seed(7)
    vector = [random.random() for _ in range(DIMENSIONS)]
    for size in ROWS:
        candidates = [(f"item {i} {TEXT}", vector) for i in range(size)]
        start = time.perf_counter()
        hybrid_order(
            candidates,
            QUERY,
            vector,
            text_of=lambda item: item[0],
            limit=6,
        )
        elapsed = (time.perf_counter() - start) * 1000
        print(f"{size:>6} rows: {elapsed:8.1f} ms per query")


if __name__ == "__main__":
    main()
