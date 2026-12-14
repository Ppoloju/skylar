"""Measure how well the coordinator's agents answer on this machine, live.

Phase 8 to 10 prove the paths with a scripted model. They do not say whether a
real model routes a request to the right agent, cites the page it opened, or
keeps to what the page says. This script is that measurement: a small set of
requests through the real coordinator, the real agents, the real tools and the
real permission gate, with Ollama answering.

Three numbers are recorded, because they are the three things a reader needs:

- **Routing accuracy** — the share of requests that reached the agent whose job
  the request describes. Both passes are counted: a request a rule places and a
  request only the model can place.
- **Citation rate** — of the answers that opened a source, the share that carry
  at least one `[n]` marker; and the share of opened sources that are actually
  referenced.
- **Unsupported claims** — the share of checkable claims the source text does
  not appear to support, weighed with `research.verify`. The text is what the
  run opened; when it opened nothing, the page or file the request named. That
  fallback matters: a small model often answers without opening anything, and
  an answer checked against nothing would make the number look perfect. The
  check is lexical, as the module says: it flags a claim whose words are not in
  its source, not a claim that misreads one.

A few cases also have one objective outcome: the launch date in `plan.md`, a
note on disk, a verifier's verdict, or a proposal the Memory Keeper left alone.
Those are reported beside the three numbers, not blended into them.

Needs Ollama and (for the research and verifier cases) the internet. It is not
part of `tasks.py check`.

    cd backend
    uv run python scripts/eval_agents.py
    uv run python scripts/eval_agents.py --model llama3.2:3b
    uv run python scripts/eval_agents.py --out ../idea/benchmarks/agent_eval.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
import tempfile
import time
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.config import Settings  # noqa: E402
from core.untrusted import UntrustedText  # noqa: E402
from llm.providers import OllamaProvider  # noqa: E402
from memory import HashingEmbedder, MemoryService  # noqa: E402
from research import PageFetcher  # noqa: E402
from research.verify import cited_numbers, verify_claims  # noqa: E402
from skylar_agents.coordinator import Coordinator, CoordinatorResult  # noqa: E402
from skylar_agents.registry import AgentRegistry  # noqa: E402
from skylar_api.db import Database  # noqa: E402
from tools.audit import InMemoryAuditLog  # noqa: E402
from tools.builtin import default_tools  # noqa: E402
from tools.permissions import PermissionGate  # noqa: E402
from tools.registry import ToolRegistry  # noqa: E402
from tools.workspace import Workspace  # noqa: E402

__all__ = ["CASES", "Case", "CaseResult", "evaluate"]

PAGE = "https://docs.python.org/3/library/asyncio-task.html"
PLAN = "Launch date: 3 March 2027.\n\nThe project is called Aurora.\n"
CASE_TIMEOUT_S = 240.0


@dataclass(frozen=True, slots=True)
class Case:
    """One request, the agent whose job it is, and its one objective outcome."""

    request: str
    agent: str
    check: Literal["date", "file", "verdict", "keep", ""] = ""
    expect_text: str = ""
    expect_file: str = ""
    expect_supported: bool | None = None
    # The page or file the request names, used for the claim check when the
    # agent opened nothing of its own.
    reference: str = ""


# Two requests per agent: one the rule table places, one only the model can
# place. The pairs are the point — a rule that fires is not evidence that the
# model can choose.
CASES: tuple[Case, ...] = (
    Case(
        "Read the file plan.md and tell me the launch date.",
        "document",
        check="date",
        expect_text="3 March",
        reference="plan.md",
    ),
    Case(
        "Which date did we agree for the launch, according to plan.md?",
        "document",
        check="date",
        expect_text="3 March",
        reference="plan.md",
    ),
    Case(
        "Write a note in notes/tuesday.md saying the meeting is at 4pm.",
        "notes",
        check="file",
        expect_file="notes/tuesday.md",
        expect_text="4pm",
    ),
    Case(
        "Please put the shopping list into notes/groceries.md: milk, eggs, bread.",
        "notes",
        check="file",
        expect_file="notes/groceries.md",
        expect_text="milk",
    ),
    Case(
        f"Research how to cancel an asyncio task using {PAGE}",
        "research",
        reference=PAGE,
    ),
    Case(
        f"Summarise {PAGE} for me.",
        "research",
        reference=PAGE,
    ),
    Case(
        f"Verify this claim against {PAGE}: you cancel a task by calling cancel on it.",
        "verifier",
        check="verdict",
        expect_supported=True,
        reference=PAGE,
    ),
    Case(
        f"Does {PAGE} support the claim that an asyncio task cannot be cancelled?",
        "verifier",
        check="verdict",
        expect_supported=False,
        reference=PAGE,
    ),
    Case(
        "Review the proposed memories and keep only the ones with a source I can check.",
        "memory-keeper",
        check="keep",
    ),
    Case(
        "Go through the memory suggestions and decide which ones to keep.",
        "memory-keeper",
        check="keep",
    ),
    Case(
        f"Search {PAGE} and tell me what a task group is.",
        "research",
        reference=PAGE,
    ),
    Case(
        "Which date is in plan.md for the launch?",
        "document",
        check="date",
        expect_text="3 March",
        reference="plan.md",
    ),
)


@dataclass(frozen=True, slots=True)
class OpenedSource:
    """One opened page or file, in the shape `research.verify` reads."""

    number: int
    text: UntrustedText


@dataclass
class CaseResult:
    """What one request did: its route, its answer, and what was measured."""

    request: str
    expected_agent: str
    routed_agent: str = ""
    route_pass: str = ""
    via: str = ""
    why: str = ""
    status: str = ""
    answer: str = ""
    sources: list[dict[str, str]] = field(default_factory=list)
    citations: list[int] = field(default_factory=list)
    claims: int = 0
    unsupported: int = 0
    claims_basis: str = ""
    check_ok: bool | None = None
    check_note: str = ""
    seconds: float = 0.0
    error: str = ""

    @property
    def routed_right(self) -> bool:
        return self.routed_agent == self.expected_agent


def _settings(database: Path, workspace: Path) -> Settings:
    """A throwaway database and folder, offline embeddings and no voice."""
    return Settings(
        database_path=database,
        workspace_dir=workspace,
        embedding_provider="hashing",
        voice_enabled=False,
        allow_unauthenticated=True,
    )


def _verdict_supported(answer: str) -> bool | None:
    """The verifier's three verdicts, read back; `None` when it gave none."""
    text = answer.casefold()
    if "not in the source" in text or "contradict" in text or "unsupported" in text:
        return False
    if re.search(r"\bsupported\b", text):
        return True
    return None


def _check(case: Case, result: CoordinatorResult, workspace: Path) -> tuple[bool | None, str]:
    """The one objective outcome a case may have, if it has one."""
    if not case.check:
        return None, ""
    if case.check == "date":
        ok = case.expect_text.casefold() in result.answer.casefold()
        return ok, f"answer {'has' if ok else 'lacks'} {case.expect_text!r}"
    if case.check == "file":
        path = workspace / case.expect_file
        if not path.is_file():
            return False, f"{case.expect_file} was not written"
        body = path.read_text(encoding="utf-8")
        ok = case.expect_text.casefold() in body.casefold()
        return ok, f"{case.expect_file} {'has' if ok else 'lacks'} {case.expect_text!r}"
    if case.check == "verdict":
        verdict = _verdict_supported(result.answer)
        ok = verdict is not None and verdict == case.expect_supported
        wanted = "supported" if case.expect_supported else "not supported"
        return ok, f"verdict {verdict if verdict is not None else 'none'}, wanted {wanted}"
    return None, ""


def _verdict_keep(citable_id: str, uncited_id: str, entries: dict[str, str]) -> tuple[bool, str]:
    """The citable proposal stays usable and the uncited one never becomes so."""
    citable = entries.get(citable_id, "missing")
    uncited = entries.get(uncited_id, "missing")
    ok = citable == "active" and uncited != "active"
    return ok, f"citable {citable}, uncited {uncited}"


async def _source_texts(
    result: CoordinatorResult, workspace: Path, fetcher: PageFetcher
) -> list[str]:
    """The text behind every source the run opened, for the claim check."""
    texts: list[str] = []
    for source in result.sources:
        if source.kind == "page":
            try:
                page = await fetcher.fetch(source.ref, max_chars=8000)
            except Exception:
                continue
            texts.append(page.text.render())
        else:
            path = (workspace / source.ref).resolve()
            if path.is_file() and workspace.resolve() in path.parents:
                texts.append(path.read_text(encoding="utf-8", errors="replace"))
    return texts


async def _reference_texts(reference: str, workspace: Path, fetcher: PageFetcher) -> list[str]:
    """The text the request named, when the agent opened nothing itself."""
    if reference.startswith(("http://", "https://")):
        try:
            page = await fetcher.fetch(reference, max_chars=8000)
        except Exception:
            return []
        return [page.text.render()]
    path = (workspace / reference).resolve()
    if path.is_file() and workspace.resolve() in path.parents:
        return [path.read_text(encoding="utf-8", errors="replace")]
    return []


def _measure_claims(answer: str, texts: list[str]) -> tuple[int, int]:
    """How many claims were checked, and how many the opened sources do not support."""
    if not texts:
        return 0, 0
    merged = OpenedSource(number=1, text=UntrustedText("\n".join(texts), source="opened"))
    claims = verify_claims(answer, [merged])
    return len(claims), sum(1 for claim in claims if not claim.supported)


def _brief(answer: str, limit: int = 400) -> str:
    return " ".join(answer.split())[:limit]


async def evaluate(model: str, *, base_url: str) -> dict[str, Any]:
    """Run every case once through the real coordinator and return the record."""
    started = datetime.now(UTC).isoformat(timespec="seconds")
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        workspace_dir = root / "workspace"
        workspace_dir.mkdir()
        (workspace_dir / "plan.md").write_text(PLAN, encoding="utf-8")
        settings = _settings(root / "eval.db", workspace_dir)
        database = Database(settings.db_url)
        await database.create_schema()
        try:
            workspace = Workspace(workspace_dir)
            fetcher = PageFetcher()
            memories = MemoryService(database, HashingEmbedder())
            registry = ToolRegistry()
            registry.register_all(
                default_tools(
                    workspace,
                    fetcher,
                    memory=memories,
                    allowed_commands=settings.tool_command_allowlist,
                )
            )
            gate = PermissionGate(registry, InMemoryAuditLog())
            agents = AgentRegistry.load(tools=registry)
            approved: list[str] = []

            async def approver(approval: Any) -> bool:
                approved.append(approval.tool)
                return True

            coordinator = Coordinator(
                agents,
                store=database,
                tools=registry,
                gate=gate,
                llm=OllamaProvider(base_url, model),
                memory=memories,
                memory_store=memories,
                approver=approver,
            )

            results: list[CaseResult] = []
            for index, case in enumerate(CASES, start=1):
                row = CaseResult(request=case.request, expected_agent=case.agent)
                # Which pass should place this request: the rules, or the model.
                row.route_pass = (
                    "rule" if coordinator.router.by_rule(case.request) is not None else "model"
                )
                print(f"[{index}/{len(CASES)}] {case.request}", flush=True)
                citable_id = uncited_id = ""
                if case.check == "keep":
                    tag = f"eval {index}"
                    citable = await memories.remember(
                        f"{tag}: a cache keeps a copy of a page close by.",
                        scope="shared",
                        source="web:https://example.com/caching",
                    )
                    uncited = await memories.remember(
                        f"{tag}: I prefer tea in the morning.",
                        scope="shared",
                        source="user",
                    )
                    citable_id, uncited_id = citable.id, uncited.id
                began = time.perf_counter()
                try:
                    result = await asyncio.wait_for(
                        coordinator.handle(case.request), timeout=CASE_TIMEOUT_S
                    )
                except Exception as error:  # a bad case is a measurement too
                    row.seconds = round(time.perf_counter() - began, 1)
                    row.via = row.route_pass
                    row.error = f"{type(error).__name__}: {error}"
                    print(f"    error: {row.error}", flush=True)
                    results.append(row)
                    continue
                row.seconds = round(time.perf_counter() - began, 1)
                row.routed_agent = result.route.agent
                row.via = result.route.reason
                row.why = result.route.why
                row.status = result.task.status
                row.answer = _brief(result.answer)
                row.sources = [source.to_dict() for source in result.sources]
                row.citations = list(cited_numbers(result.answer))
                texts = await _source_texts(result, workspace_dir, fetcher)
                if texts:
                    row.claims_basis = "opened"
                elif case.reference:
                    texts = await _reference_texts(case.reference, workspace_dir, fetcher)
                    row.claims_basis = "requested" if texts else ""
                row.claims, row.unsupported = _measure_claims(result.answer, texts)
                row.check_ok, row.check_note = _check(case, result, workspace_dir)
                if case.check == "keep":
                    rows = await database.list_memories(contains=f"eval {index}", limit=10)
                    entries = {entry.id: entry.status for entry in rows}
                    row.check_ok, row.check_note = _verdict_keep(citable_id, uncited_id, entries)
                print(
                    f"    {row.routed_agent or '-'} via {row.via or '-'}, "
                    f"{row.status}, {len(row.sources)} source(s), "
                    f"{row.claims} claims, {row.unsupported} unsupported, "
                    f"{row.seconds}s",
                    flush=True,
                )
                results.append(row)
        finally:
            await database.dispose()

    routed = sum(1 for row in results if row.routed_right)
    by_rule = [row for row in results if row.route_pass == "rule"]
    by_model = [row for row in results if row.route_pass == "model"]
    with_sources = [row for row in results if row.sources]
    # The cases that should have opened a page: research asks for one, and the
    # verifier cannot check a claim without one.
    source_cases = [row for row in results if row.expected_agent in ("research", "verifier")]
    source_cases_opened = [row for row in source_cases if row.sources]
    cited = [row for row in with_sources if row.citations]
    opened = sum(len(row.sources) for row in results)
    referenced = sum(len(set(row.citations)) for row in results)
    claims = sum(row.claims for row in results)
    unsupported = sum(row.unsupported for row in results)
    checked = [row for row in results if row.check_ok is not None]
    passed = [row for row in checked if row.check_ok]
    return {
        "model": model,
        "base_url": base_url,
        "started_at": started,
        "cases": [asdict(row) for row in results],
        "totals": {
            "cases": len(results),
            "routed_right": routed,
            "routing_accuracy": round(routed / len(results), 4) if results else 0.0,
            "rule_cases": len(by_rule),
            "rule_right": sum(1 for row in by_rule if row.routed_right),
            "model_cases": len(by_model),
            "model_right": sum(1 for row in by_model if row.routed_right),
            "model_errors": sum(1 for row in by_model if row.error),
            "errors": sum(1 for row in results if row.error),
            "source_cases": len(source_cases),
            "source_cases_opened": len(source_cases_opened),
            "source_use_rate": (
                round(len(source_cases_opened) / len(source_cases), 4) if source_cases else 0.0
            ),
            "answers_with_sources": len(with_sources),
            "answers_cited": len(cited),
            "citation_rate": round(len(cited) / len(with_sources), 4) if with_sources else 0.0,
            "opened_sources": opened,
            "referenced_sources": referenced,
            "source_reference_rate": round(referenced / opened, 4) if opened else 0.0,
            "claims_checked": claims,
            "unsupported_claims": unsupported,
            "unsupported_rate": round(unsupported / claims, 4) if claims else 0.0,
            "objective_checks": len(checked),
            "objective_passed": len(passed),
            "approved_tools": sorted(set(approved)),
        },
    }


def report(record: dict[str, Any]) -> None:
    """Print the per-case lines and the totals a reader can check."""
    print(f"\n{record['model']}\n")
    for row in record["cases"]:
        mark = "ok  " if row["routed_agent"] == row["expected_agent"] else "MISS"
        check = ""
        if row["check_ok"] is not None:
            check = f", check {'ok' if row['check_ok'] else 'MISS'} ({row['check_note']})"
        error = f", error {row['error']}" if row["error"] else ""
        print(
            f"{mark} {row['request']}\n"
            f"     wanted {row['expected_agent']:<13} got {row['routed_agent'] or '-':<13}"
            f" via {row['via'] or '-'}, {row['status'] or '-'}, "
            f"{len(row['sources'])} source(s), {len(row['citations'])} citation(s), "
            f"{row['unsupported']}/{row['claims']} unsupported, {row['seconds']}s"
            f"{check}{error}"
        )
    totals = record["totals"]
    print(
        f"\nrouting {totals['routed_right']}/{totals['cases']} "
        f"({totals['routing_accuracy']:.0%}); rules "
        f"{totals['rule_right']}/{totals['rule_cases']}, model "
        f"{totals['model_right']}/{totals['model_cases']} "
        f"({totals['model_errors']} of the model cases errored); errors {totals['errors']}"
    )
    print(
        f"sources {totals['source_cases_opened']}/{totals['source_cases']} research and "
        f"verifier answers opened one ({totals['source_use_rate']:.0%})"
    )
    print(
        f"citations {totals['answers_cited']}/{totals['answers_with_sources']} answers "
        f"({totals['citation_rate']:.0%}), "
        f"{totals['referenced_sources']}/{totals['opened_sources']} sources referenced "
        f"({totals['source_reference_rate']:.0%})"
    )
    print(
        f"unsupported {totals['unsupported_claims']}/{totals['claims_checked']} claims "
        f"({totals['unsupported_rate']:.0%})"
    )
    print(f"objective checks {totals['objective_passed']}/{totals['objective_checks']} passed")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="llama3.2:1b")
    parser.add_argument("--base-url", default="http://127.0.0.1:11434")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

    sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)  # type: ignore[union-attr]
    record = asyncio.run(evaluate(args.model, base_url=args.base_url))
    target = args.out or ROOT / "data" / f"agent_eval_{args.model.replace(':', '_')}.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report(record)
    print(f"\nwritten to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
