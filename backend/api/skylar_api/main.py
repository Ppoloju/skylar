"""The Phase 4 API: streaming chat, saved history, and a token on every route.

Compared with the walking skeleton, the messages now live in SQLAlchemy tables
(PostgreSQL when configured, SQLite for local work), older turns are summarised instead
of silently dropped, every failure has one JSON shape, and the API refuses to
start without an access token unless that is turned off on purpose.

Stopping follows the contract in `idea/`: a client disconnect
halts the stream, the text produced so far is saved once with `stopped` set, and
the run ends with `{"stopped": true}` rather than an error.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import platform
import secrets
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Coroutine, Sequence
from contextlib import asynccontextmanager, suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any, Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, FastAPI, Header, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, model_validator

from core.config import PROJECT_ROOT, Settings, address_allowed, check_bind, skylar_home
from core.errors import ConfigError, PermissionDenied
from core.logging import (
    configure_logging,
    current_request_id,
    register_secrets,
    reset_request_id,
    set_request_id,
)
from core.prompts import load_prompt
from core.types import Message
from llm import LLMProvider, Route, Router, build_router
from memory import (
    STATUSES,
    Chunk,
    DocumentError,
    DocumentService,
    Embedder,
    HashingEmbedder,
    MemoryEntry,
    MemoryService,
    OllamaEmbedder,
    block_for_prompt,
    documents_block,
    explicit_memory,
    parse_scope,
)
from research import (
    DEFAULT_SEARXNG_URL,
    PageFetcher,
    ResearchPipeline,
    SQLiteResearchCache,
    build_search_provider,
)
from skylar_agents import runs as run_log
from skylar_agents import tasks as task_board
from skylar_agents.budgets import ConcurrencyLimit, ConcurrencyLimiter, DailyBudget, day_key
from skylar_agents.coordinator import Coordinator
from skylar_agents.loop import AgentLoop, AgentRun, RunStatus
from skylar_agents.registry import AgentRegistry
from skylar_api import __version__
from skylar_api.adapters.devpilot import M12Adapter, ModuleUnavailable
from skylar_api.adapters.llm import LLMAdapter, ModuleLLMProvider
from skylar_api.approvals import ApprovalDesk, DBAuditLog
from skylar_api.context import build_context
from skylar_api.db import Database
from skylar_api.devices import hash_device_token, new_device_token
from skylar_api.errors import APIError, error_body, install_error_handlers
from skylar_api.headers import SecurityHeaders
from skylar_api.limits import BodySizeLimit, RateLimiter
from skylar_api.models import DeviceTokenRow
from skylar_api.modules.api import router as module_api_router
from skylar_api.modules.authorization import ModuleScopeDenied, authorize_module_scope
from skylar_api.modules.health import HealthPoller
from skylar_api.modules.heavy import HeavyWorkloadGuard
from skylar_api.modules.idempotency import IdempotencyStore
from skylar_api.modules.registry import ModuleRegistryError, load_registry
from skylar_api.modules.router import ModuleRouter
from skylar_api.modules.scheduler import ModuleScheduler
from skylar_api.modules.tokens import ModuleTokenService
from skylar_api.runs import KillSwitch, RunRegistry
from tools.builtin import default_tools
from tools.permissions import Approval, PermissionGate
from tools.registry import Tool, ToolRegistry
from tools.types import Origin
from tools.workspace import Workspace
from voice import AudioClip, VoiceEngines, build_voice

STATIC_DIR = Path(__file__).resolve().parent / "static"
# The React build, when there is one: production serves one origin, so the page
# and the API share a token and no CORS rule stands between them.
WEB_DIST = PROJECT_ROOT.parent / "frontend" / "dist"
DEFAULT_CONVERSATION = "default"

log = logging.getLogger("skylar.api")

Next = Callable[[Request], Awaitable[Response]]


class ChatRequest(BaseModel):
    """One message from the page."""

    message: str = Field(min_length=1, max_length=8000)
    conversation_id: str = Field(default=DEFAULT_CONVERSATION, max_length=64)


class LLMStreamRequest(BaseModel):
    """One prompt for the optional streamed LLM complete route."""

    model_config = ConfigDict(extra="forbid")

    prompt: str = Field(min_length=1, max_length=32000)
    model: str | None = Field(default=None, min_length=1, max_length=100)


class DevPilotScanRequest(BaseModel):
    """One read-only M12 scan request proxied through the central adapter."""

    model_config = ConfigDict(extra="forbid")

    repo: str = Field(min_length=1, max_length=200)
    label: str | None = Field(default=None, min_length=1, max_length=100)
    changed_only: bool = False
    base_commit: str | None = Field(default=None, min_length=1, max_length=200)
    head_commit: str | None = Field(default=None, min_length=1, max_length=200)

    @model_validator(mode="after")
    def _commit_pair_and_safe_refs(self) -> DevPilotScanRequest:
        refs = (self.base_commit, self.head_commit)
        if any(refs) and not all(refs):
            raise ValueError("base_commit and head_commit must be given together")
        for value in refs:
            if value is not None and (value.startswith("-") or ".." in value):
                raise ValueError("commit ref must not start with '-' or contain '..'")
        return self


class DevPilotReportRequest(BaseModel):
    """One saved M12 run report."""

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(min_length=1, max_length=100)
    format: Literal["json", "markdown", "sarif"] = "json"


class DevPilotCompareRequest(BaseModel):
    """Compare two saved M12 runs."""

    model_config = ConfigDict(extra="forbid")

    base_run_id: str = Field(min_length=1, max_length=100)
    head_run_id: str = Field(min_length=1, max_length=100)


class AgentRequest(BaseModel):
    """One question, and the mode that decides whether a tool may run."""

    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=8000)
    conversation_id: str = Field(default=DEFAULT_CONVERSATION, max_length=64)
    # `ask` is the safe default: no tools are offered, so nothing can act. `assist`
    # offers them, and a call that changes something still waits for a person.
    # Autonomous mode is not in the prototype.
    mode: Literal["ask", "assist"] = "ask"
    # Hardening task 19: typed text is at the keyboard. Voice is heard words;
    # a call above read level from a voice run must confirm on screen.
    origin: Origin = Origin.TYPED


class ResearchRequest(BaseModel):
    """One question for the web research route."""

    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=1, max_length=8000)
    conversation_id: str = Field(default=DEFAULT_CONVERSATION, max_length=64)


class CoordinatorAsk(BaseModel):
    """One request for the coordinator: a task, one agent, and its answer."""

    model_config = ConfigDict(extra="forbid")

    request: str = Field(min_length=1, max_length=8000)
    # Optional: a caller that already knows which agent should do the work.
    agent: str | None = Field(default=None, max_length=32)
    title: str = Field(default="", max_length=200)
    origin: Origin = Origin.TYPED


class SpeakRequest(BaseModel):
    """What to say, and how fast; `null` means the configured speed."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=4000)
    speed: float | None = Field(default=None, gt=0, le=2)


class MemoryCreate(BaseModel):
    """A memory the user saves on purpose; `shared` becomes a proposal."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=4000)
    scope: str = Field(default="user", max_length=64)


class MemoryUpdate(BaseModel):
    """Editing the text re-embeds it, so search follows the correction."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=4000)


class TaskCreate(BaseModel):
    """One piece of work for one agent; `parent_task` makes it a subtask."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    assigned_agent: str = Field(min_length=1, max_length=32)
    description: str = Field(default="", max_length=4000)
    created_by: str = Field(default="user", max_length=64)
    parent_task: str | None = Field(default=None, max_length=32)


class TaskCheckout(BaseModel):
    """Which run claims the task; that run id is what the lock stores."""

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(min_length=1, max_length=64)


class TaskFinish(BaseModel):
    """One run's outcome, with the version it read when it claimed the task."""

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(min_length=1, max_length=64)
    status: Literal["done", "failed", "stopped"]
    status_version: int = Field(ge=0)
    result_summary: str = Field(default="", max_length=2000)


class SettingsUpdate(BaseModel):
    """The model to use; `null` restores the one the environment configured."""

    model_config = ConfigDict(extra="forbid")

    provider: str | None = Field(default=None, max_length=64)
    model: str | None = Field(default=None, max_length=128)


class SettingsImport(BaseModel):
    """An exported model/provider choice to apply."""

    model_config = ConfigDict(extra="forbid")

    provider: str | None = Field(default=None, max_length=64)
    model: str | None = Field(default=None, max_length=128)


class DevicePair(BaseModel):
    """A name for the new device token, so a revoked one is easy to recognise."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=80)


class ModuleTokenAction(BaseModel):
    """One module token rotation or revocation request; no token is accepted here."""

    model_config = ConfigDict(extra="forbid")

    module_id: str = Field(min_length=1, max_length=64)
    label: str = Field(min_length=1, max_length=80)


def _event(payload: dict[str, Any]) -> str:
    """Server-sent event, the format the browser reads with a stream reader."""
    return f"data: {json.dumps(payload)}\n\n"


def _month() -> str:
    """The billing month key, in UTC so a travelling laptop does not change it."""
    return datetime.now(UTC).strftime("%Y-%m")


def _stored_selection(raw: str) -> tuple[str, str] | None:
    """The provider and model `/api/settings` saved, if it wrote a usable pair."""
    try:
        data = json.loads(raw)
    except ValueError:
        return None
    if isinstance(data, dict):
        provider, model = data.get("provider"), data.get("model")
        if isinstance(provider, str) and isinstance(model, str) and model:
            return provider, model
    return None


def _point_at(engine: LLMProvider | Router, provider: str, model: str) -> None:
    """Make one route answer with `model`, whether or not it is on offer now."""
    if isinstance(engine, Router):
        engine.prefer(provider, model)
    elif provider == engine.name:
        engine.model = model


def _select_model(engine: LLMProvider | Router, provider: str | None, model: str) -> bool:
    """Select a model some route can answer with right now, or report that none can."""
    if not isinstance(engine, Router):
        if provider not in (None, engine.name):
            return False
        engine.model = model
        return True
    for route in engine.available_routes():
        if route.model == model and provider in (None, route.name):
            engine.prefer(route.name, model)
            return True
    return False


def _build_engine(settings: Settings) -> LLMProvider | Router:
    """Use the E03 LLM module for chat when its flag and the network switch are on."""
    if settings.use_module_llm and settings.network_allowed:
        adapter = LLMAdapter(settings=settings)
        if adapter.enabled:
            module_provider = ModuleLLMProvider(adapter, model=settings.model or "")
            return Router(
                [Route(module_provider)],
                local_only=True,
                monthly_budget_usd=settings.monthly_cloud_budget,
                first_token_timeout_s=settings.first_token_timeout_s,
            )
    return build_router(settings)


def _answering(engine: LLMProvider | Router) -> tuple[str, str]:
    """The provider and model that would answer a request right now.

    The router keeps a chosen cloud model at the front of its routes, but drops
    it from the usable ones when the month's budget is spent or the mode is
    local-only. Reporting the selection then would name a model that never
    speaks, so ask for the route that would actually be called.
    """
    if isinstance(engine, Router):
        routes = engine.available_routes()
        if routes:
            return routes[0].name, routes[0].model
    return engine.name, engine.model


async def _catalogue(engine: LLMProvider | Router, provider: str, selected: str) -> dict[str, Any]:
    """Every model the available routes can answer with, for the selector.

    A local provider may know about more than the one configured model: Ollama
    lists what has actually been pulled. A provider that is down simply
    contributes nothing, so a dead Ollama does not break the page.
    """
    routes = engine.available_routes() if isinstance(engine, Router) else (Route(engine),)
    models: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for route in routes:
        for name in await route.provider.available_models():
            if (route.name, name) in seen:
                continue
            seen.add((route.name, name))
            models.append(
                {
                    "id": name,
                    "provider": route.name,
                    "local": route.is_local,
                    "selected": name == selected and route.name == provider,
                }
            )
    return {"models": models}


async def save_answer(
    db: Database,
    conversation_id: str,
    parts: list[str],
    model: str,
    *,
    stopped: bool,
    memories_used: list[dict[str, Any]] | None = None,
    citations: list[dict[str, Any]] | None = None,
) -> int:
    """Write a reply even if the request that produced it is being cancelled.

    A closed tab cancels the streaming task. Without the shield, that cancellation
    can land inside the insert and lose the partial answer; with it, the write
    finishes on its own before the cancellation is re-raised.
    """
    return await asyncio.shield(
        db.add_message(
            conversation_id,
            "assistant",
            "".join(parts),
            model,
            stopped=stopped,
            memories_used=memories_used,
            citations=citations,
        )
    )


def _agent_answer(run: AgentRun) -> str:
    """The answer, or an honest line when the run ended without one."""
    if run.answer:
        return run.answer
    if run.status is RunStatus.DENIED:
        return "The tool call was denied or expired, so nothing ran."
    if run.status is RunStatus.STEP_LIMIT:
        return "The run stopped at the step limit without an answer."
    if run.status is RunStatus.BUDGET_STOPPED:
        return f"{run.budget.message}." if run.budget is not None else "A budget stopped the run."
    return "(no answer)"


STREAM_HEARTBEAT_S = 15.0
_BACKGROUND_TASKS: set[asyncio.Task[Any]] = set()


def _spawn(coroutine: Coroutine[Any, Any, Any]) -> None:
    task: asyncio.Task[Any] = asyncio.create_task(coroutine)
    _BACKGROUND_TASKS.add(task)
    task.add_done_callback(_BACKGROUND_TASKS.discard)


async def _relay_stream(
    stream: AsyncIterator[dict[str, Any]],
    *,
    on_event: Callable[[dict[str, Any]], Awaitable[None]] | None = None,
    on_cancel: Callable[[str], Coroutine[Any, Any, Any]] | None = None,
    heartbeat_s: float | None = None,
) -> AsyncIterator[str]:
    """Relay module SSE events with a keepalive comment and cancel on disconnect."""
    interval = STREAM_HEARTBEAT_S if heartbeat_s is None else heartbeat_s
    queue: asyncio.Queue[tuple[str, Any]] = asyncio.Queue()

    async def pump() -> None:
        try:
            async for event in stream:
                await queue.put(("event", event))
            await queue.put(("done", None))
        except asyncio.CancelledError:
            raise
        except Exception as exc:  # passed to the route for an error event
            await queue.put(("error", exc))

    worker = asyncio.create_task(pump())
    task_id: str | None = None
    finished = False
    try:
        while True:
            try:
                kind, value = await asyncio.wait_for(queue.get(), timeout=interval)
            except TimeoutError:
                yield ": keepalive\n\n"
                continue
            if kind == "done":
                finished = True
                break
            if kind == "error":
                raise value
            event = value
            if isinstance(event, dict) and event.get("type") == "started":
                candidate = event.get("task_id")
                if isinstance(candidate, str) and candidate:
                    task_id = candidate
            if isinstance(event, dict) and on_event is not None:
                with suppress(Exception):
                    await on_event(event)
            yield f"data: {json.dumps(event)}\n\n"
    finally:
        if not finished:
            worker.cancel()
            if task_id and on_cancel is not None:
                with suppress(Exception):
                    _spawn(on_cancel(task_id))
        with suppress(Exception, asyncio.CancelledError):
            await worker


def create_app(
    settings: Settings | None = None,
    provider: LLMProvider | None = None,
    voice: VoiceEngines | None = None,
    embedder: Embedder | None = None,
    tools: Sequence[Tool] | None = None,
    research: ResearchPipeline | None = None,
) -> FastAPI:
    """Build the app. Tests pass a `FakeProvider`, fake voice engines, the offline
    embedder and their own tools; the real app reads the environment and builds the
    local speech and embedding engines and the Phase 9 and 10 tools."""
    settings = settings or Settings.from_env()
    # Phase 12.2 (ADR-011): the app refuses to start on a non-loopback interface
    # unless the switch is set and the address is on the allow-list.
    try:
        check_bind(
            settings.bind_host,
            allow_remote=settings.allow_remote,
            allowlist=settings.remote_allowlist,
        )
    except ValueError as error:
        raise ConfigError(str(error)) from error
    token = settings.access_token.get_secret_value()
    if not token and not settings.allow_unauthenticated:
        # 4.5: an assistant with local file and model access is not open by default.
        raise ConfigError(
            "no access token is set: add SKYLAR_ACCESS_TOKEN to .env, or set "
            "SKYLAR_ALLOW_UNAUTHENTICATED=1 to run an open API on purpose"
        )

    configure_logging()
    # A token that reaches a log message by accident is replaced before it is written.
    register_secrets(settings.secret_values())
    try:
        module_registry = load_registry()
    except ModuleRegistryError as error:
        raise ConfigError(f"invalid module registry: {error}") from error
    _db_holder: dict[str, Any] = {}

    async def _lifecycle_audit(tool: str, state: str) -> None:
        db = _db_holder.get("db")
        if db is not None:
            await db.add_audit_event(tool=tool, state=state, decided_by="central")

    module_scheduler = ModuleScheduler(
        module_registry,
        settings.module_token_dir,
        idle_check_s=30.0,
        lifecycle_audit=_lifecycle_audit,
    )
    module_health_poller = HealthPoller(
        module_registry, interval_s=30.0, timeout_s=5.0, lifecycle_audit=_lifecycle_audit
    )
    idempotency_store = IdempotencyStore(skylar_home() / "data" / "idempotency.json")
    module_rate_limiters = {
        m.id: RateLimiter(settings.rate_limit_per_minute) for m in module_registry.enabled()
    }

    async def _module_audit(module_id: str, capability: str, state: str) -> None:
        await db.add_audit_event(
            tool=f"module.{module_id}.call",
            state=state,
            inputs_summary=capability[:120],
            decided_by="central",
        )

    module_router = ModuleRouter(
        module_registry,
        token_dir=settings.module_token_dir,
        health=module_health_poller,
        scheduler=module_scheduler,
        idempotency=idempotency_store,
        rate_limiters=module_rate_limiters,
        audit=_module_audit,
        timeout_s=30.0,
    )
    heavy_guard = HeavyWorkloadGuard(max_concurrent=1, queue_size=2)
    system_prompt = load_prompt("chat")
    db = Database(settings.db_url)
    _db_holder["db"] = db
    module_tokens = ModuleTokenService(db, settings.module_token_dir, settings.module_data_dirs)
    # The router applies the timeout, retries, fallback and budget rules; tests can
    # still pass one provider directly.
    engine = provider or _build_engine(settings)
    general_limit = RateLimiter(settings.rate_limit_per_minute)
    chat_limit = RateLimiter(settings.chat_rate_limit_per_minute)
    # Phase 12.4: every paired device gets its own bucket, keyed by its id.
    device_limit = RateLimiter(settings.device_rate_limit_per_minute)
    runs = RunRegistry()
    # Hardening task 22: one switch for all runs, agents, voice and tools.
    kill_switch = KillSwitch()
    # Phase 10.8: two agent runs at once on this laptop, and a cap on the day.
    # The coordinator holds a slot around each run (10.9); the caps are read here
    # so `/api/runs/limits` and the coordinator cannot disagree about them.
    run_slots = ConcurrencyLimiter(settings.max_concurrent_runs)
    daily_budget = DailyBudget(
        max_tokens=settings.agent_tokens_per_day, max_runs=settings.agent_runs_per_day
    )

    # Memory is local: the embedding model is the Ollama one already installed.
    # Tests pass the hashing embedder, so nothing reaches the network.
    embeddings = embedder or (
        OllamaEmbedder(settings.ollama_url, settings.embedding_model)
        if settings.embedding_provider != "hashing" and settings.network_allowed
        else HashingEmbedder()
    )
    memories = MemoryService(db, embeddings)
    documents = DocumentService(db, embeddings)

    # Phase 9.4: the tools, the gate that decides, and the desk that turns a
    # pending call into a question the page can answer. `open_url` gets research's
    # fetcher, so Phase 8's page limits and private-address rules still apply.
    # The memory tools get the service above, so the Memory Keeper reviews the
    # same queue the memory view shows (Phase 10.13).
    tool_audit = DBAuditLog(db)
    # The tools SKYLAR ships. Agent files are checked against this catalogue rather
    # than a test's narrower registry, so a typo in a tool name stops startup.
    page_fetcher = PageFetcher()
    shipped = ToolRegistry()
    shipped.register_all(
        default_tools(Workspace(settings.workspace_dir), page_fetcher, memory=memories)
    )
    # Phase 8 wired into the API: the same pipeline the package tests cover, with
    # the local SearXNG instance first, DuckDuckGo second, and a cache beside the
    # database so the same question is not searched twice. It is built on the
    # first research turn, not at startup, so creating the app opens no cache
    # file. Tests pass their own pipeline.
    research_holder: list[ResearchPipeline | None] = [research]

    def research_engine() -> ResearchPipeline:
        pipeline = research_holder[0]
        if pipeline is None:
            if settings.network_allowed:
                search: Any = build_search_provider(settings.searxng_url or DEFAULT_SEARXNG_URL)
            else:
                from research.search import DisabledSearchProvider

                search = DisabledSearchProvider()
            pipeline = ResearchPipeline(
                search=search,
                fetcher=page_fetcher,
                llm=engine,
                cache=SQLiteResearchCache(settings.database_path.with_name("research_cache.db")),
            )
            research_holder[0] = pipeline
        return pipeline

    registry = shipped
    if tools is not None:
        registry = ToolRegistry()
        registry.register_all(list(tools))
    # Phase 10.3: one folder per agent, checked while the app is built; a file that
    # names a tool, skill, scope or field this version does not know stops the app.
    agents = AgentRegistry.load(tools=shipped)
    gate = PermissionGate(registry, tool_audit, approval_ttl_s=settings.tool_approval_ttl_s)
    # Ask mode's gate knows no tools at all, so a proposal is an unknown-tool error
    # the model can read, never a call that runs. That is what "never acts" means.
    ask_gate = PermissionGate(
        ToolRegistry(), tool_audit, approval_ttl_s=settings.tool_approval_ttl_s
    )
    desk = ApprovalDesk(gate)

    # Voice is optional: a missing voice file or Piper disables it with a reason
    # the page can show, rather than stopping an otherwise working assistant.
    speech = voice
    voice_problem = ""
    if speech is None:
        if settings.voice_enabled:
            try:
                speech = build_voice(settings)
            except ConfigError as error:
                voice_problem = str(error)
                log.warning("voice is off: %s", error)
        else:
            voice_problem = "voice is disabled (VOICE_ENABLED=0)"

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        # Spend is stored, so a restart does not hand the cloud a fresh budget.
        if isinstance(engine, Router):
            engine.set_spent(await db.month_spend(_month()))
        # A model chosen in the UI survives a restart; the environment is the default.
        stored = await db.get_setting("model")
        saved = _stored_selection(stored) if stored else None
        if saved is not None:
            _select_model(engine, *saved)
        module_scheduler.start_all()
        module_health_poller.start()
        module_scheduler.start()
        # Warn early when an enabled module reports a different version.
        adapter = M12Adapter(settings=settings, max_retries=settings.m12_max_retries)
        if adapter.enabled:
            with suppress(Exception):
                health = await adapter.health()
                version = health.get("version")
                if version != "0.1.0":
                    log.warning("m12 module version mismatch: %s (expected 0.1.0)", version)
        yield
        await module_health_poller.stop()
        await module_scheduler.stop()
        # The resident Piper worker is a child process; it must not outlive the app.
        close_voice = getattr(speech.tts, "close", None) if speech is not None else None
        if close_voice is not None:
            close_voice()
        await db.dispose()

    # No `/docs`, `/redoc` or `/openapi.json`: they are unauthenticated, and the
    # schema is exported by `scripts/export_openapi.py` for the page's types.
    app = FastAPI(
        title="SKYLAR API",
        version=__version__,
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    install_error_handlers(app)

    # Added innermost first: CORS wraps the size check, so even a 413 can be read
    # by the allowed front-end origin.
    app.add_middleware(
        BodySizeLimit,
        max_bytes=settings.max_request_bytes,
        # A PDF is a file, not JSON; only the upload route gets the larger cap.
        path_limits={"/api/documents": settings.max_document_bytes},
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
        expose_headers=["X-Request-ID"],
        allow_credentials=False,
    )
    # Added last, so it is the outermost layer: a 401, a 413 or an error answer
    # carries the same policy as a normal one.
    app.add_middleware(SecurityHeaders, hsts=settings.tls_enabled)

    def require_not_halted() -> None:
        """Refuse new work while the kill switch is on."""
        if kill_switch.halted:
            raise APIError(
                503,
                "kill_switch",
                "the kill switch is on; release it before starting new work",
            )

    async def require_token(
        request: Request, authorization: Annotated[str | None, Header()] = None
    ) -> None:
        """Every data route checks the token: the master token or a device token.

        A device token is found by its hash and must not be revoked (Phase 12.4).
        Each device has its own rate-limit bucket, separate from the client
        address and from the master token.
        """
        if not token:
            return
        # Constant-time compare, so the token cannot be guessed a character at a time.
        if authorization is not None and secrets.compare_digest(authorization, f"Bearer {token}"):
            return
        presented = (
            authorization[len("Bearer ") :]
            if authorization is not None and authorization.startswith("Bearer ")
            else ""
        )
        if presented:
            device = await db.find_active_device(hash_device_token(presented))
            if device is not None:
                wait = device_limit.retry_after(f"device:{device.id}")
                if wait > 0:
                    seconds = max(1, int(wait + 0.999))
                    raise APIError(
                        429,
                        "rate_limited",
                        f"too many requests; try again in {seconds} second(s)",
                        headers={"Retry-After": str(seconds)},
                    )
                request.state.device_id = device.id
                await db.touch_device(device.id)
                return
        raise APIError(401, "unauthorized", "invalid or missing token")

    def require_master(request: Request) -> None:
        """Only the master token may pair, list or revoke a device."""
        if getattr(request.state, "device_id", None) is not None:
            raise APIError(403, "forbidden", "only the master token can manage devices")

    async def require_module_scope(request: Request, module_id: str, scope: str) -> None:
        """Check central registry scopes before the gateway calls a module."""
        try:
            authorize_module_scope(request.app.state.module_registry, module_id, scope)
        except ModuleScopeDenied as error:
            with suppress(Exception):
                await request.app.state.db.add_audit_event(
                    tool=f"module.{module_id}.authorization",
                    state="denied",
                    inputs_summary=scope[:120],
                    decided_by="central",
                )
            raise APIError(403, "forbidden", str(error)) from error

    app.state.settings = settings
    app.state.db = db
    app.state.module_registry = module_registry
    app.state.module_processes = module_scheduler
    app.state.module_scheduler = module_scheduler
    app.state.module_health_poller = module_health_poller
    app.state.module_router = module_router
    app.state.heavy_guard = heavy_guard
    app.state.idempotency_store = idempotency_store
    app.state.module_tokens = module_tokens
    app.state.provider = engine
    app.state.voice = speech
    app.state.memories = memories
    app.state.documents = documents
    app.state.tools = registry
    app.state.agents = agents
    app.state.approvals = gate
    app.state.run_slots = run_slots
    app.state.daily_budget = daily_budget
    app.state.kill_switch = kill_switch
    # Phase 10.9: the coordinator is core, not an agent. It writes the request on
    # the board, routes it to one loaded agent, and keeps that agent's run record
    # — so a run only ever starts here, under the slot and day caps above.
    coordinator = Coordinator(
        agents,
        store=db,
        tools=registry,
        gate=gate,
        llm=engine,
        memory=memories,
        memory_store=memories,
        limiter=run_slots,
        daily=daily_budget,
    )
    app.state.coordinator = coordinator

    @app.middleware("http")
    async def with_request_id(request: Request, call_next: Next) -> Response:
        """Give every log line in this request the same id, and time the request."""
        request_token = set_request_id()
        started = time.perf_counter()
        try:
            client_host = request.client.host if request.client else ""
            if settings.allow_remote and not address_allowed(
                client_host, settings.remote_allowlist
            ):
                log.warning(
                    "refused a client outside SKYLAR_REMOTE_ALLOWLIST",
                    extra={"path": request.url.path},
                )
                response: Response = JSONResponse(
                    status_code=403,
                    content=error_body(
                        "forbidden_client", "this address is not in SKYLAR_REMOTE_ALLOWLIST"
                    ),
                )
            else:
                response = await call_next(request)
        except Exception:
            log.exception(
                "request failed",
                extra={"method": request.method, "path": request.url.path},
            )
            raise
        else:
            response.headers["X-Request-ID"] = current_request_id()
            log.info(
                "request",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "status": response.status_code,
                    "ms": round((time.perf_counter() - started) * 1000, 1),
                },
            )
            return response
        finally:
            reset_request_id(request_token)

    # Every route that returns data goes on this router, so it cannot forget the
    # token or the general rate limit. The page itself stays public: it holds no
    # data, and a browser cannot send a header while it is loading the page.
    api = APIRouter(dependencies=[Depends(require_token), Depends(general_limit)])

    @api.get("/health")
    def health() -> dict[str, str]:
        """Is the API up, and which model would answer?"""
        provider, model = _answering(engine)
        return {"status": "ok", "provider": provider, "model": model}

    @api.get("/version")
    def version() -> dict[str, str]:
        """Which build is running: version, commit (when the image knows it), Python."""
        return {
            "name": "skylar-api",
            "version": __version__,
            "build": os.environ.get("SKYLAR_BUILD_SHA", "dev"),
            "python": platform.python_version(),
        }

    def device_snapshot(row: DeviceTokenRow) -> dict[str, Any]:
        """What the device list shows; the token and its hash are never included."""
        return {
            "id": row.id,
            "name": row.name,
            "created_at": row.created_at.isoformat() if row.created_at else "",
            "last_used_at": row.last_used_at.isoformat() if row.last_used_at else None,
            "revoked_at": row.revoked_at.isoformat() if row.revoked_at else None,
            "active": row.revoked_at is None,
        }

    @api.get("/api/devices", dependencies=[Depends(require_master)])
    async def devices_list() -> dict[str, Any]:
        """The paired devices, newest first; a revoked device stays listed."""
        rows = await db.list_devices()
        return {"devices": [device_snapshot(row) for row in rows]}

    @api.post("/api/devices/pair", dependencies=[Depends(require_master)])
    async def devices_pair(body: DevicePair) -> dict[str, Any]:
        """Make one token for one device. The token is shown once and stored as a hash."""
        name = body.name.strip()
        if not name:
            raise APIError(400, "invalid_request", "name the device, for example phone")
        token = new_device_token()
        row = await db.create_device(name=name, token_hash=hash_device_token(token))
        log.info("device paired", extra={"device_id": row.id, "device": row.name})
        return {"device": device_snapshot(row), "token": token}

    @api.delete("/api/devices/{device_id}", dependencies=[Depends(require_master)])
    async def devices_revoke(device_id: str) -> dict[str, Any]:
        """Revoke one device token; its next request gets 401, others keep working."""
        if not await db.revoke_device(device_id):
            raise APIError(404, "not_found", "no device with that id")
        log.warning("device token revoked", extra={"device_id": device_id})
        return {"revoked": True, "id": device_id}

    @api.get("/api/messages")
    async def messages(
        conversation_id: Annotated[str, Query(max_length=64)] = DEFAULT_CONVERSATION,
    ) -> dict[str, list[dict[str, Any]]]:
        """One saved conversation, oldest first, so the page can rebuild itself."""
        return {"messages": await db.recent_message_dicts(conversation_id, limit=100)}

    @api.get("/api/conversations")
    async def conversations() -> dict[str, list[dict[str, Any]]]:
        """The threads that exist, newest activity first."""
        return {"conversations": await db.list_conversations()}

    @api.get("/api/models")
    async def models() -> dict[str, Any]:
        """The models that may answer right now, including the ones Ollama has."""
        data = await _catalogue(engine, *_answering(engine))
        if data["models"]:
            await db.set_setting("models_cache", json.dumps(data))
            return data
        # Ollama is down: fall back to the last model list seen.
        cached = await db.get_setting("models_cache")
        if cached:
            with suppress(ValueError):
                stored = json.loads(cached)
                if isinstance(stored, dict) and stored.get("models"):
                    return stored
        return data

    @api.get("/api/audit")
    async def audit(limit: Annotated[int, Query(ge=1, le=500)] = 100) -> dict[str, Any]:
        """The stored tool log, newest first, for the activity view."""
        return {"events": await db.audit_events(limit=limit)}

    @api.get("/api/audit/export")
    async def audit_export() -> Response:
        """Download the audit log as a JSON file."""
        events = await db.audit_events(limit=5000)
        body = json.dumps({"events": events}, indent=2)
        return Response(
            content=body,
            media_type="application/json",
            headers={"Content-Disposition": 'attachment; filename="skylar-audit.json"'},
        )

    def public_module_token(row: dict[str, Any]) -> dict[str, Any]:
        """What the token view shows: never the plain token or its full hash."""
        return {key: value for key, value in row.items() if key not in {"token", "token_hash"}}

    def module_token_error(error: ValueError) -> APIError:
        """Map service refusals to a clear status without repeating secrets."""
        message = str(error)
        if "already exists" in message:
            return APIError(409, "conflict", message)
        if "unknown token label" in message:
            return APIError(404, "not_found", message)
        return APIError(400, "invalid_request", message)

    @api.get("/api/modules/tokens", dependencies=[Depends(require_master)])
    async def module_tokens_list(
        module_id: Annotated[str | None, Query(max_length=64)] = None,
    ) -> dict[str, Any]:
        """Module token metadata, newest first; hashes and plain tokens stay hidden."""
        try:
            rows = await module_tokens.list_tokens(module_id)
        except ValueError as error:
            raise module_token_error(error) from error
        tokens = [public_module_token(row) for row in rows]
        return {"module_tokens": tokens, "count": len(tokens)}

    @api.post("/api/modules/tokens/rotate", dependencies=[Depends(require_master)])
    async def module_tokens_rotate(body: ModuleTokenAction) -> dict[str, Any]:
        """Create a new active module token and keep its plain value off the API."""
        try:
            row = await module_tokens.rotate(body.module_id, body.label, actor="central")
        except ValueError as error:
            raise module_token_error(error) from error
        log.info(
            "module token rotated",
            extra={"module_id": row["module_id"], "label": row["label"]},
        )
        return {"module_token": public_module_token(row)}

    @api.post("/api/modules/tokens/revoke", dependencies=[Depends(require_master)])
    async def module_tokens_revoke(body: ModuleTokenAction) -> dict[str, Any]:
        """Revoke one module token label; its next module call gets a 401."""
        try:
            row = await module_tokens.revoke(body.module_id, body.label, actor="central")
        except ValueError as error:
            raise module_token_error(error) from error
        log.warning(
            "module token revoked",
            extra={"module_id": row["module_id"], "label": row["label"]},
        )
        return {"module_token": public_module_token(row)}

    @api.get("/api/modules/tokens/audit", dependencies=[Depends(require_master)])
    async def module_tokens_audit(
        limit: Annotated[int, Query(ge=1, le=500)] = 100,
    ) -> dict[str, Any]:
        """Central audit events for module token rotation and revocation."""
        return {"events": await module_tokens.audit(limit)}

    # --- tools and approvals (Phase 9) ---------------------------------------

    def approval_snapshot(approval: Approval) -> dict[str, Any]:
        """What the panel shows: the summary, the deadline and the decision."""
        return approval.model_dump(
            mode="json",
            include={
                "id",
                "tool",
                "risk",
                "summary",
                "status",
                "requested_at",
                "expires_at",
                "decided_by",
            },
        )

    @api.get("/api/approvals")
    async def approvals_list() -> dict[str, Any]:
        """Every tool call waiting for a person; an overdue one is denied first."""
        return {"approvals": [approval_snapshot(row) for row in desk.pending()]}

    async def decide(approval_id: str, *, approved: bool) -> dict[str, Any]:
        """Record one person's answer, which also releases the run that is waiting."""
        try:
            # The decision is flushed before the run is released, so the stored log
            # always reads `approved` before the `attempted` it allowed.
            approval = await desk.answer(
                approval_id, approved=approved, before_release=tool_audit.flush
            )
        except LookupError as error:
            raise APIError(404, "not_found", str(error)) from error
        except PermissionDenied as error:
            raise APIError(409, "approval_not_pending", str(error)) from error
        await tool_audit.flush()
        log.info(
            "approval decided",
            extra={"approval_id": approval.id, "tool": approval.tool, "approved": approved},
        )
        return {"approval": approval_snapshot(approval)}

    @api.post("/api/approvals/{approval_id}/approve")
    async def approvals_approve(approval_id: str) -> dict[str, Any]:
        """Let the waiting call run."""
        return await decide(approval_id, approved=True)

    @api.post("/api/approvals/{approval_id}/deny")
    async def approvals_deny(approval_id: str) -> dict[str, Any]:
        """Refuse it; a denied call never runs, even later."""
        return await decide(approval_id, approved=False)

    # --- task board (Phase 10.4) ---------------------------------------------

    def task_snapshot(task: task_board.Task) -> dict[str, Any]:
        return task.to_dict()

    async def parent_depth(task_id: str) -> int:
        """How deep a task sits, by walking up its parents; a loop is refused."""
        depth = 0
        seen: set[str] = set()
        current: str | None = task_id
        while current is not None:
            if current in seen:
                raise APIError(409, "conflict", "the parent chain loops")
            seen.add(current)
            parent = await db.get_task(current)
            if parent is None:
                raise APIError(404, "not_found", f"no task with id {current}")
            depth += 1
            current = parent.parent_task
        return depth

    @api.get("/api/tasks")
    async def tasks_list(
        status: Annotated[str | None, Query(max_length=16)] = None,
        agent: Annotated[str | None, Query(max_length=32)] = None,
        limit: Annotated[int, Query(ge=1, le=500)] = 100,
    ) -> dict[str, Any]:
        """The board, newest first, optionally narrowed to one status or agent."""
        if status is not None and status not in task_board.STATUSES:
            raise APIError(
                400,
                "invalid_request",
                "status must be open, checked_out, done, failed or stopped",
            )
        rows = await db.list_tasks(status=status, assigned_agent=agent, limit=limit)
        return {"tasks": [task_snapshot(row) for row in rows], "count": len(rows)}

    @api.get("/api/tasks/{task_id}")
    async def tasks_get(task_id: str) -> dict[str, Any]:
        """One task, including the run that holds it while it is checked out."""
        task = await db.get_task(task_id)
        if task is None:
            raise APIError(404, "not_found", "no task with that id")
        return {"task": task_snapshot(task)}

    @api.post("/api/tasks")
    async def tasks_create(body: TaskCreate) -> dict[str, Any]:
        """Put work on the board for an agent that was loaded at startup.

        An agent-created task is checked against its own `can_delegate_to`, so an
        agent cannot hand work to someone it was never allowed to use. A subtask
        may only sit under a task that exists, and never deeper than two levels.
        """
        task_board.check_creator(body.created_by, agents)
        task_board.check_assignment(body.assigned_agent, body.created_by, agents)
        if (
            body.parent_task is not None
            and await parent_depth(body.parent_task) + 1 > task_board.MAX_DEPTH
        ):
            raise APIError(400, "invalid_request", "subtasks stop at two levels")
        task = await db.create_task(
            title=body.title,
            description=body.description,
            assigned_agent=body.assigned_agent,
            created_by=body.created_by,
            parent_task=body.parent_task,
        )
        log.info(
            "task created",
            extra={"task_id": task.id, "agent": task.assigned_agent, "by": task.created_by},
        )
        return {"task": task_snapshot(task)}

    @api.post("/api/tasks/{task_id}/checkout")
    async def tasks_checkout(task_id: str, body: TaskCheckout) -> dict[str, Any]:
        """Claim a task for one run; a second run holding it is a 409, never a queue."""
        task = await db.checkout_task(task_id, body.run_id)
        if task is None:
            existing = await db.get_task(task_id)
            if existing is None:
                raise APIError(404, "not_found", "no task with that id")
            if existing.checked_out_by_run:
                raise APIError(
                    409,
                    "conflict",
                    f"task is already checked out by run {existing.checked_out_by_run}",
                )
            raise APIError(409, "conflict", f"task is {existing.status}, not open")
        log.info("task checked out", extra={"task_id": task.id, "run_id": body.run_id})
        return {"task": task_snapshot(task)}

    @api.post("/api/tasks/{task_id}/finish")
    async def tasks_finish(task_id: str, body: TaskFinish) -> dict[str, Any]:
        """Record the holding run's result and release the lock.

        Only the run that claimed the task, at the version it read, can finish it:
        a different run is a 409, and so is a version that has already moved on.
        """
        task = await db.finish_task(
            task_id,
            run_id=body.run_id,
            status=body.status,
            result_summary=body.result_summary,
            expected_version=body.status_version,
        )
        if task is None:
            existing = await db.get_task(task_id)
            if existing is None:
                raise APIError(404, "not_found", "no task with that id")
            if existing.checked_out_by_run != body.run_id:
                raise APIError(409, "conflict", "that run does not hold this task")
            raise APIError(
                409,
                "conflict",
                f"the task has moved on to version {existing.status_version}",
            )
        log.info(
            "task finished",
            extra={"task_id": task.id, "run_id": body.run_id, "status": task.status},
        )
        return {"task": task_snapshot(task)}

    # --- runs (Phase 10.6) ---------------------------------------------------

    @api.get("/api/runs")
    async def runs_list(
        agent: Annotated[str | None, Query(max_length=32)] = None,
        status: Annotated[str | None, Query(max_length=24)] = None,
        task: Annotated[str | None, Query(max_length=32)] = None,
        limit: Annotated[int, Query(ge=1, le=500)] = 100,
    ) -> dict[str, Any]:
        """What each agent run spent and how it ended, newest first."""
        if status is not None and status not in run_log.STATUSES:
            raise APIError(
                400,
                "invalid_request",
                f"status must be one of: {', '.join(run_log.STATUSES)}",
            )
        rows = await db.list_runs(agent=agent, status=status, task_id=task, limit=limit)
        return {"runs": [run.to_dict() for run in rows], "count": len(rows)}

    @api.get("/api/runs/limits")
    async def runs_limits() -> dict[str, Any]:
        """What the machine and today have left for agent runs.

        Counted from the `runs` table, so the page shows the same numbers the
        coordinator must obey instead of a second guess at them.
        """
        usage = await db.usage_on(day_key())
        return {
            "limits": {
                "max_concurrent": run_slots.max_concurrent,
                "max_tokens_per_day": daily_budget.max_tokens,
                "max_runs_per_day": daily_budget.max_runs,
            },
            "used": {
                "day": usage.day,
                "runs": usage.runs,
                "tokens": usage.tokens,
                "running": run_slots.active,
            },
            "full": run_slots.full,
        }

    @api.get("/api/runs/{run_id}")
    async def runs_get(run_id: str) -> dict[str, Any]:
        """One run, with the tools it used, the memories it touched and its errors."""
        run = await db.get_run(run_id)
        if run is None:
            raise APIError(404, "not_found", "no run with that id")
        return {"run": run.to_dict()}

    # --- coordinator (Phase 10.9) --------------------------------------------

    @api.post("/api/coordinator", dependencies=[Depends(chat_limit), Depends(require_not_halted)])
    async def coordinator_request(body: CoordinatorAsk) -> dict[str, Any]:
        """One request becomes one task for one agent, and its answer comes back.

        Routing is rule first and model second; naming `agent` skips both. The
        answer carries the pages and files the run actually opened. A call that
        needs a person holds this request open while `ApprovalDesk.ask` waits, the
        same way `/api/agent` does, so a Notes write approved from the page
        finishes here instead of ending `stopped` (Phase 10.11). The run id is
        reserved before the agent starts, which is what the page's Stop button
        names. A full machine is a 409 instead of a queued task.
        """
        run_id = uuid4().hex
        stopping = runs.open(run_id)

        async def approver(approval: Approval) -> bool:
            return await desk.ask(approval, stop=stopping)

        try:
            result = await coordinator.handle(
                body.request,
                agent=body.agent,
                title=body.title,
                run_id=run_id,
                approver=approver,
                stop=stopping,
                origin=body.origin,
            )
        except ConcurrencyLimit as error:
            raise APIError(409, "busy", str(error)) from error
        finally:
            runs.close(run_id)
            # The audit rows this request queued belong to the page's Activity
            # view; a run that ended `stopped` must still show its denial.
            await tool_audit.flush()
        log.info(
            "coordinator routed",
            extra={
                "task_id": result.task.id,
                "agent": result.route.agent,
                "via": result.route.reason,
                "status": result.task.status,
                "sources": len(result.sources),
            },
        )
        return {"result": result.to_dict()}

    @api.post("/api/agent", dependencies=[Depends(chat_limit), Depends(require_not_halted)])
    async def agent_turn(body: AgentRequest) -> StreamingResponse:
        """One question with tools, streamed so Stop has a handle while it waits.

        The first event carries the `run_id`, so `POST /api/runs/{run_id}/stop`
        works even while a call is held for a person. Stopping ends that wait as
        a denial (recorded with `decided_by="stopped"`), the loop returns
        `denied`, and the stream closes with `{"stopped": true}`. An answer from
        the panel, or the approval's own expiry, releases the same wait.

        In `ask` mode the loop is given a gate with no tools, so the model answers
        from the conversation and a proposal becomes an error it can read; in
        `assist` mode the tools are offered and the gate still asks before one
        that changes anything runs.
        """
        run_id = uuid4().hex
        stopping = runs.open(run_id)
        chosen = gate if body.mode == "assist" else ask_gate

        async def approver(approval: Approval) -> bool:
            return await desk.ask(approval, stop=stopping)

        async def events() -> AsyncIterator[str]:
            try:
                yield _event({"run_id": run_id})
                await db.add_message(body.conversation_id, "user", body.message)
                loop = AgentLoop(gate=chosen, llm=engine, approver=approver)
                run = await loop.run(body.message, origin=body.origin)
                await tool_audit.flush()
                stopped = stopping.is_set()
                await db.add_message(
                    body.conversation_id,
                    "assistant",
                    _agent_answer(run),
                    _answering(engine)[1],
                    stopped=stopped or run.status is not RunStatus.ANSWERED,
                )
                log.info(
                    "agent run",
                    extra={
                        "run_id": run_id,
                        "mode": body.mode,
                        "status": run.status.value,
                        "steps": len(run.steps),
                        "origin": body.origin.value,
                    },
                )
                yield _event({"agent": run.to_dict()})
                if stopped:
                    yield _event({"stopped": True})
                else:
                    yield _event({"done": True, "model": _answering(engine)[1]})
            finally:
                runs.close(run_id)

        return StreamingResponse(
            events(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
        )

    # --- memory (Phase 7) ----------------------------------------------------

    def memory_scope(raw: str | None) -> str | None:
        """The scope filter, or a 400 naming the forms that exist."""
        if raw is None or not raw.strip():
            return None
        try:
            return parse_scope(raw)
        except ValueError as error:
            raise APIError(400, "invalid_request", str(error)) from error

    @api.get("/api/memories")
    async def memories_list(
        scope: Annotated[str | None, Query(max_length=64)] = None,
        status: Annotated[str | None, Query(max_length=16)] = None,
        q: Annotated[str | None, Query(max_length=200)] = None,
        limit: Annotated[int, Query(ge=1, le=1000)] = 200,
    ) -> dict[str, Any]:
        """The explorer's list: newest first, narrowed by a plain-text substring.

        Chat recall is semantic; this view stays predictable so a search for a
        word the user remembers always finds the row containing it.
        """
        if status is not None and status not in STATUSES:
            raise APIError(400, "invalid_request", "status must be proposed, active or archived")
        rows = await db.list_memories(
            scope=memory_scope(scope), status=status, contains=q, limit=limit
        )
        return {"memories": [row.to_dict() for row in rows], "count": len(rows)}

    @api.get("/api/memories/export")
    async def memories_export() -> dict[str, Any]:
        """Everything, as JSON the user can keep or move to another machine."""
        return await memories.export()

    # --- export and delete everything (Phase 11.3) ---------------------------

    @api.get("/api/export")
    async def export_all() -> dict[str, Any]:
        """Every conversation, memory, document, task, run and audit row as JSON."""
        return await db.export_all()

    @api.delete("/api/data")
    async def delete_all(confirm: Annotated[str, Query()] = "") -> dict[str, Any]:
        """Delete every stored row; the query string is the confirmation."""
        if confirm != "delete-everything":
            raise APIError(
                400,
                "confirmation_required",
                "pass ?confirm=delete-everything to delete every stored row",
            )
        counts = await db.delete_all()
        log.warning("all data deleted", extra={"rows": counts})
        return {"deleted": counts, "total": sum(counts.values())}

    @api.post("/api/memories")
    async def memories_create(body: MemoryCreate) -> dict[str, Any]:
        """Save a memory on purpose. A `shared` write lands in the review queue."""
        try:
            entry = await memories.remember(body.text, scope=body.scope, source="user")
        except ValueError as error:
            raise APIError(400, "invalid_request", str(error)) from error
        log.info(
            "memory saved",
            extra={"memory_id": entry.id, "scope": entry.scope, "status": entry.status},
        )
        return {"memory": entry.to_dict()}

    @api.put("/api/memories/{memory_id}")
    async def memories_update(memory_id: str, body: MemoryUpdate) -> dict[str, Any]:
        """Edit the text and re-embed it; status changes go through review."""
        try:
            entry = await memories.edit(memory_id, body.text)
        except ValueError as error:
            raise APIError(400, "invalid_request", str(error)) from error
        if entry is None:
            raise APIError(404, "not_found", "no memory with that id")
        return {"memory": entry.to_dict()}

    @api.delete("/api/memories/{memory_id}")
    async def memories_delete(memory_id: str) -> dict[str, Any]:
        """Delete a memory and its embedding; retrieval cannot find it afterwards."""
        if not await memories.forget(memory_id):
            raise APIError(404, "not_found", "no memory with that id")
        log.info("memory deleted", extra={"memory_id": memory_id})
        return {"deleted": True, "id": memory_id}

    async def review(memory_id: str, *, approve: bool) -> dict[str, Any]:
        entry = await memories.review(memory_id, approve=approve)
        if entry is None:
            raise APIError(404, "not_found", "no proposed memory with that id")
        log.info(
            "memory reviewed",
            extra={"memory_id": entry.id, "status": entry.status, "approved": approve},
        )
        return {"memory": entry.to_dict()}

    @api.post("/api/memories/{memory_id}/approve")
    async def memories_approve(memory_id: str) -> dict[str, Any]:
        """Accept a proposed memory so every reader may use it."""
        return await review(memory_id, approve=True)

    @api.post("/api/memories/{memory_id}/reject")
    async def memories_reject(memory_id: str) -> dict[str, Any]:
        """Archive a proposal. The row stays, so the decision is auditable."""
        return await review(memory_id, approve=False)

    # --- documents (Phase 7.6) -----------------------------------------------

    @api.get("/api/documents")
    async def documents_list() -> dict[str, Any]:
        """What has been uploaded, newest first, without any chunk text."""
        rows = await documents.documents()
        return {"documents": [row.to_dict() for row in rows], "count": len(rows)}

    @api.post("/api/documents", dependencies=[Depends(chat_limit)])
    async def documents_upload(
        raw: Request,
        name: Annotated[str, Query(min_length=1, max_length=200)],
    ) -> dict[str, Any]:
        """Store one PDF or DOCX. The body is the file, so nothing needs multipart.

        Extraction happens here: only pages and chunks are stored, never the
        original bytes, and a scan with no text layer is refused with a reason.
        """
        body = await raw.body()
        if not body:
            raise APIError(400, "invalid_request", "send the file in the request body")
        try:
            stored = await documents.ingest(name, body)
        except DocumentError as error:
            raise APIError(400, "invalid_request", str(error)) from error
        log.info(
            "document stored",
            extra={"document_id": stored.id, "kind": stored.kind, "chunks": stored.chunks},
        )
        return {"document": stored.to_dict()}

    @api.delete("/api/documents/{document_id}")
    async def documents_delete(document_id: str) -> dict[str, Any]:
        """Delete a document and every chunk; an answer can no longer cite it."""
        if not await documents.forget(document_id):
            raise APIError(404, "not_found", "no document with that id")
        log.info("document deleted", extra={"document_id": document_id})
        return {"deleted": True, "id": document_id}

    def settings_snapshot() -> dict[str, Any]:
        """What the settings view shows; secrets are never included."""
        provider, model = _answering(engine)
        return {
            "model": model,
            "provider": provider,
            "llm_mode": settings.llm_mode,
            "default": {"provider": settings.provider, "model": settings.model},
        }

    @api.get("/api/settings")
    def read_settings() -> dict[str, Any]:
        """The selected model, the provider serving it and the routing mode."""
        return settings_snapshot()

    @api.get("/api/settings/export")
    def export_settings() -> dict[str, Any]:
        """Non-secret settings the user can move to another machine."""
        return {
            **settings_snapshot(),
            "network_allowed": settings.network_allowed,
            "use_module_m12": settings.use_module_m12,
        }

    @api.post("/api/settings/import")
    async def import_settings(body: SettingsImport) -> dict[str, Any]:
        """Apply an exported model/provider choice."""
        if body.model is not None:
            if not _select_model(engine, body.provider, body.model.strip()):
                raise APIError(400, "invalid_request", "that model is not available now")
            await db.set_setting(
                "model", json.dumps({"provider": engine.name, "model": body.model.strip()})
            )
        return {**settings_snapshot(), "imported": True}

    @api.put("/api/settings")
    async def write_settings(body: SettingsUpdate) -> dict[str, Any]:
        """Select a model the router can answer with, and remember the choice."""
        if "model" not in body.model_fields_set:
            raise APIError(400, "invalid_request", "include model, or null to reset")
        if body.model is None:
            # Reset: the environment's choice, even if Ollama cannot list it now.
            model = settings.model
            _point_at(engine, settings.provider, model)
        else:
            model = body.model.strip()
            if not model:
                raise APIError(400, "invalid_request", "model must not be blank")
            if not _select_model(engine, body.provider, model):
                raise APIError(400, "invalid_request", "that model is not available now")
        await db.set_setting("model", json.dumps({"provider": engine.name, "model": model}))
        log.info("model changed", extra={"provider": engine.name, "model": model})
        return settings_snapshot()

    def configured_voice() -> VoiceEngines:
        """The engines, or the honest reason there are none."""
        if speech is None:
            raise APIError(503, "voice_unavailable", voice_problem or "voice is not configured")
        return speech

    @api.get("/api/voice")
    def voice_status() -> dict[str, Any]:
        """Whether the page may offer the microphone, and which engines answer."""
        return {
            "available": speech is not None,
            "stt": speech.stt.name if speech else "",
            "tts": speech.tts.name if speech else "",
            "voice": settings.piper_voice if speech else "",
            "speed": settings.speech_speed,
            "reason": voice_problem,
        }

    @api.post(
        "/api/voice/transcribe",
        dependencies=[Depends(chat_limit), Depends(require_not_halted)],
    )
    @api.post(
        "/voice/transcribe",
        dependencies=[Depends(chat_limit), Depends(require_not_halted)],
        include_in_schema=False,
    )
    async def transcribe(raw: Request) -> dict[str, Any]:
        """Turn one held-button recording into text.

        The body is the recording itself, so the browser sends the blob it made
        and nothing has to be parsed as multipart. An empty transcript is a valid
        answer: it means the clip held no speech, not that the request failed.
        """
        engines = configured_voice()
        body = await raw.body()
        if not body:
            raise APIError(400, "invalid_request", "send recorded audio in the request body")
        if len(body) > settings.max_request_bytes:
            raise APIError(413, "too_large", "the recording is too big")
        started = time.perf_counter()
        transcript = await engines.stt.transcribe(AudioClip(data=body))
        elapsed = round((time.perf_counter() - started) * 1000, 1)
        log.info(
            "voice transcribed",
            extra={"ms": elapsed, "chars": len(transcript.text), "bytes": len(body)},
        )
        return {
            "text": transcript.text,
            "language": transcript.language,
            "duration_s": transcript.duration_s,
            "ms": elapsed,
        }

    @api.post(
        "/api/voice/speak",
        dependencies=[Depends(chat_limit), Depends(require_not_halted)],
    )
    @api.post(
        "/voice/speak",
        dependencies=[Depends(chat_limit), Depends(require_not_halted)],
        include_in_schema=False,
    )
    async def speak(body: SpeakRequest) -> Response:
        """Speak one reply and return the WAV itself, so the page can play or stop it."""
        engines = configured_voice()
        started = time.perf_counter()
        clip = await engines.tts.synthesize(
            body.text, speed=body.speed if body.speed is not None else settings.speech_speed
        )
        elapsed = round((time.perf_counter() - started) * 1000, 1)
        log.info("voice synthesized", extra={"ms": elapsed, "chars": len(body.text)})
        return Response(
            content=clip.data,
            media_type=f"audio/{clip.format}",
            headers={
                "Cache-Control": "no-store",
                "X-Speech-Ms": str(elapsed),
                "X-Sample-Rate": str(clip.sample_rate),
            },
        )

    @api.post("/api/runs/{run_id}/stop")
    def stop_run(run_id: str) -> dict[str, Any]:
        """Ask one run to stop; `stopped: false` means it had already finished."""
        return {"run_id": run_id, "stopped": runs.stop(run_id)}

    @api.get("/api/kill-switch")
    def kill_switch_status() -> dict[str, Any]:
        """Whether the switch is on."""
        return {"halted": kill_switch.halted}

    @api.post("/api/kill-switch")
    def kill_switch_on() -> dict[str, Any]:
        """Stop every open run and refuse new agents, voice and tools."""
        stopped = kill_switch.engage(runs)
        log.warning("kill switch engaged", extra={"stopped": stopped})
        return {"halted": True, "stopped": stopped}

    @api.delete("/api/kill-switch")
    def kill_switch_off() -> dict[str, Any]:
        """Release the switch so new work can start again."""
        kill_switch.release()
        log.warning("kill switch released")
        return {"halted": False}

    @api.post("/api/chat", dependencies=[Depends(chat_limit), Depends(require_not_halted)])
    @api.post(
        "/chat",
        dependencies=[Depends(chat_limit), Depends(require_not_halted)],
        include_in_schema=False,
    )
    async def chat(request: ChatRequest, raw: Request) -> StreamingResponse:
        """Save the question, stream the answer, then save the answer.

        The history comes from `build_context`: a sliding window plus a summary of
        whatever has already fallen out of it.
        """
        conversation = request.conversation_id
        # "Remember that ..." is the user's own instruction, so it is saved before
        # the model answers and survives even a failed or stopped run.
        saved_memory: MemoryEntry | None = None
        fact = explicit_memory(request.message)
        if settings.memory_enabled and fact:
            try:
                saved_memory = await memories.remember(fact, scope="user", source="user")
            except ValueError as error:  # too long, or nothing but whitespace
                log.warning("could not save a memory: %s", error)

        await db.add_message(conversation, "user", request.message)
        history: list[Message] = await build_context(
            db,
            engine,
            conversation,
            prompt=system_prompt,
            window=settings.context_window,
            max_chars=settings.context_max_chars,
        )

        # Recall happens before the first token, so a failed embedding model must
        # never turn into a failed reply: it degrades to answering without memory.
        recalled: list[MemoryEntry] = []
        if settings.memory_enabled and settings.memory_token_budget > 0:
            try:
                recalled = await memories.recall(
                    request.message,
                    scopes=("user", "shared"),
                    token_budget=settings.memory_token_budget,
                    limit=settings.memory_max_items,
                    min_score=settings.memory_min_score,
                )
            except Exception:
                log.warning("memory recall failed; answering without it", exc_info=True)
        cited: list[Chunk] = []
        if settings.knowledge_enabled and settings.knowledge_token_budget > 0:
            try:
                cited = await documents.search(
                    request.message,
                    limit=settings.knowledge_max_items,
                    min_score=settings.knowledge_min_score,
                    token_budget=settings.knowledge_token_budget,
                )
            except Exception:
                log.warning("document search failed; answering without it", exc_info=True)

        # Context blocks go after the system prompt and before the conversation,
        # in a fixed order, so the prompt reads the same way every turn.
        blocks = [block for block in (block_for_prompt(recalled), documents_block(cited)) if block]
        for offset, block in enumerate(blocks, start=1):
            history.insert(offset, Message(role="system", content=block))
        memories_used = [
            {"id": entry.id, "scope": entry.scope, "text": entry.text} for entry in recalled
        ]
        citations = [chunk.citation() for chunk in cited]

        run_id = uuid4().hex
        stopping = runs.open(run_id)
        spent_before = getattr(engine, "spent_usd", 0.0)

        async def events() -> AsyncIterator[str]:
            parts: list[str] = []
            stopped = False
            saved = False
            # Whatever answers next is what this reply is labelled with, so a
            # fallback is not recorded under a model that never spoke.
            model = _answering(engine)[1]
            stream = engine.stream(history)
            try:
                # The page needs the handle before the first token reaches it.
                yield _event({"run_id": run_id})
                if memories_used:
                    yield _event({"memories": memories_used})
                if citations:
                    yield _event({"citations": citations})
                if saved_memory is not None:
                    yield _event({"memory_saved": saved_memory.to_dict()})
                async for delta in stream:
                    # A stop request or a closed tab ends the run before this token
                    # is shown or saved.
                    if stopping.is_set() or await raw.is_disconnected():
                        stopped = True
                        break
                    parts.append(delta)
                    yield _event({"delta": delta})
                message_id = await save_answer(
                    db,
                    conversation,
                    parts,
                    model,
                    stopped=stopped,
                    memories_used=memories_used,
                    citations=citations,
                )
                saved = True
                if stopped:
                    log.info("chat stopped", extra={"run_id": run_id})
                    yield _event({"stopped": True, "message_id": message_id})
                else:
                    yield _event({"done": True, "message_id": message_id, "model": model})
            except asyncio.CancelledError:
                # The client went away and the whole request was cancelled. Save
                # what was produced, shielded, then let the cancellation through.
                if not saved and parts:
                    await save_answer(
                        db,
                        conversation,
                        parts,
                        model,
                        stopped=True,
                        memories_used=memories_used,
                        citations=citations,
                    )
                raise
            except Exception as error:  # reported to the page; the run must not hang
                log.exception("chat failed", extra={"provider": engine.name})
                detail = f"{type(error).__name__}: {error}"
                if not saved and parts:
                    await save_answer(
                        db,
                        conversation,
                        parts,
                        model,
                        stopped=False,
                        memories_used=memories_used,
                        citations=citations,
                    )
                    saved = True
                yield _event({"error": detail})
            finally:
                runs.close(run_id)
                # Closing the generator cancels the provider call behind it.
                close = getattr(stream, "aclose", None)
                if close is not None:
                    await close()
                # Phase 3 kept spend in memory; now a restart cannot reset the budget.
                spent_after = getattr(engine, "spent_usd", 0.0)
                if spent_after > spent_before:
                    await asyncio.shield(db.add_spend(spent_after - spent_before, _month()))

        return StreamingResponse(
            events(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
        )

    @api.post("/api/research", dependencies=[Depends(chat_limit), Depends(require_not_halted)])
    async def research_ask(request: ResearchRequest) -> dict[str, Any]:
        """Answer a question from the web, save both turns, and return the sources.

        The question and answer are saved like any chat turn, so the page shows
        them again after a reload. Each source is stored as a citation with its
        link; the passage itself stays out of the database.
        """
        conversation = request.conversation_id
        await db.add_message(conversation, "user", request.question)
        answer = await research_engine().research(request.question)
        content = answer.answer.strip()
        if answer.unsupported_claims:
            flagged = "\n".join(f"- {claim.text}" for claim in answer.unsupported_claims)
            content = f"{content}\n\nFlagged as unsupported by the sources:\n{flagged}"
        citations = [
            {
                "document_id": source.url,
                "document": source.title,
                "page": None,
                "text": "",
                "url": source.url,
            }
            for source in answer.sources
        ]
        model = answer.model or _answering(engine)[1]
        message_id = await save_answer(
            db, conversation, [content], model, stopped=False, citations=citations
        )
        log.info(
            "research answered",
            extra={"sources": len(answer.sources), "cached": answer.cached},
        )
        return {**answer.to_dict(), "markdown": answer.to_markdown(), "message_id": message_id}

    @api.get(
        "/api/modules/m12/health", dependencies=[Depends(require_token), Depends(general_limit)]
    )
    async def module_m12_health(request: Request) -> Any:
        """Central adapter proof: read-only M12 health behind a feature flag."""
        adapter = M12Adapter(
            settings=request.app.state.settings,
            max_retries=request.app.state.settings.m12_max_retries,
        )
        if not adapter.enabled:
            await request.app.state.db.add_audit_event(
                tool="module.m12.health", state="disabled", decided_by="central"
            )
            return {"enabled": False, "status": "disabled"}
        try:
            health = await adapter.health()
            names: list[str] = []
            with suppress(Exception):
                caps = await adapter.capabilities()
                if isinstance(caps, dict):
                    names = [
                        str(item.get("name"))
                        for item in caps.get("capabilities", [])
                        if isinstance(item, dict) and item.get("name")
                    ]
            await request.app.state.db.add_audit_event(
                tool="module.m12.health", state="ok", decided_by="central"
            )
            return {
                "enabled": True,
                "health": health,
                "compatible": health.get("version") == "0.1.0",
                "capabilities": names,
            }
        except ModuleUnavailable as exc:
            await request.app.state.db.add_audit_event(
                tool="module.m12.health", state="failed", decided_by="central"
            )
            return {
                "enabled": True,
                "status": "unavailable",
                "detail": str(exc.detail),
            }

    @api.get(
        "/api/modules/llm/health", dependencies=[Depends(require_token), Depends(general_limit)]
    )
    async def module_llm_health(request: Request) -> Any:
        """Status of the optional LLM module behind the network gate."""
        adapter = LLMAdapter(settings=request.app.state.settings)
        if not adapter.enabled:
            await request.app.state.db.add_audit_event(
                tool="module.llm.health", state="disabled", decided_by="central"
            )
            return {"enabled": False, "status": "disabled"}
        try:
            health = await adapter.health()
            names: list[str] = []
            with suppress(Exception):
                caps = await adapter.capabilities()
                if isinstance(caps, dict):
                    names = [
                        str(item.get("name"))
                        for item in caps.get("capabilities", [])
                        if isinstance(item, dict) and item.get("name")
                    ]
            await request.app.state.db.add_audit_event(
                tool="module.llm.health", state="ok", decided_by="central"
            )
            return {
                "enabled": True,
                "health": health,
                "compatible": health.get("version") == "0.1.0",
                "capabilities": names,
            }
        except ModuleUnavailable as exc:
            await request.app.state.db.add_audit_event(
                tool="module.llm.health", state="failed", decided_by="central"
            )
            return {"enabled": True, "status": "unavailable", "detail": str(exc.detail)}

    @api.post(
        "/api/modules/llm/complete/stream",
        dependencies=[Depends(require_token), Depends(general_limit)],
    )
    async def module_llm_complete_stream(
        request: Request, body: LLMStreamRequest
    ) -> StreamingResponse:
        """Pass one streamed model reply through from the optional LLM module."""
        adapter = LLMAdapter(settings=request.app.state.settings)
        if not adapter.enabled:
            await request.app.state.db.add_audit_event(
                tool="module.llm.stream", state="disabled", decided_by="central"
            )
            raise APIError(503, "unavailable", "LLM adapter is disabled by feature flag")
        await require_module_scope(request, "llm", "llm.complete")
        request_key = str(uuid4())
        model_summary = body.model or "default"

        async def cancel_task(task_id: str) -> Any:
            return await adapter.cancel_task(task_id)

        async def remember(event: dict[str, Any]) -> None:
            if event.get("type") == "done":
                with suppress(Exception):
                    await request.app.state.db.add_audit_event(
                        tool="module.llm.stream",
                        state="ok",
                        inputs_summary=model_summary,
                        decided_by="central",
                    )

        async def events() -> AsyncIterator[str]:
            try:
                async for chunk in _relay_stream(
                    adapter.stream_complete(body.prompt, model=body.model, request_id=request_key),
                    on_event=remember,
                    on_cancel=cancel_task,
                ):
                    yield chunk
            except ModuleUnavailable as exc:
                with suppress(Exception):
                    await request.app.state.db.add_audit_event(
                        tool="module.llm.stream",
                        state="failed",
                        inputs_summary=model_summary,
                        decided_by="central",
                    )
                error = {
                    "type": "error",
                    "task_id": None,
                    "error": {
                        "code": "unavailable",
                        "message": str(exc.detail),
                        "request_id": request_key,
                    },
                }
                yield f"data: {json.dumps(error)}\n\n"
            except Exception:
                with suppress(Exception):
                    await request.app.state.db.add_audit_event(
                        tool="module.llm.stream",
                        state="failed",
                        inputs_summary=model_summary,
                        decided_by="central",
                    )
                error = {
                    "type": "error",
                    "task_id": None,
                    "error": {
                        "code": "internal_error",
                        "message": "the stream failed",
                        "request_id": request_key,
                    },
                }
                yield f"data: {json.dumps(error)}\n\n"

        return StreamingResponse(
            events(),
            media_type="text/event-stream",
            headers={"X-Request-ID": request_key, "Cache-Control": "no-cache"},
        )

    @api.get("/api/modules/m12/runs", dependencies=[Depends(require_token), Depends(general_limit)])
    async def module_m12_runs(request: Request) -> Any:
        """Recent M12 scans saved by the scan route."""
        raw = await request.app.state.db.get_setting("m12_history")
        runs: list[Any] = []
        if raw:
            with suppress(ValueError):
                loaded = json.loads(raw)
                if isinstance(loaded, list):
                    runs = loaded
        return {"runs": runs}

    @api.post(
        "/api/modules/m12/report", dependencies=[Depends(require_token), Depends(general_limit)]
    )
    async def module_m12_report(request: Request, body: DevPilotReportRequest) -> Any:
        """Open one saved M12 report as JSON or Markdown."""
        adapter = M12Adapter(
            settings=request.app.state.settings,
            max_retries=request.app.state.settings.m12_max_retries,
        )
        if not adapter.enabled:
            raise APIError(503, "unavailable", "M12 adapter is disabled by feature flag")
        await require_module_scope(request, "m12", "repo.report")
        try:
            return await adapter.report(body.run_id, format=body.format)
        except ModuleUnavailable as exc:
            return {"status": "unavailable", "detail": str(exc.detail), "run_id": body.run_id}

    @api.post(
        "/api/modules/m12/compare", dependencies=[Depends(require_token), Depends(general_limit)]
    )
    async def module_m12_compare(request: Request, body: DevPilotCompareRequest) -> Any:
        """Compare two saved M12 scans."""
        adapter = M12Adapter(
            settings=request.app.state.settings,
            max_retries=request.app.state.settings.m12_max_retries,
        )
        if not adapter.enabled:
            raise APIError(503, "unavailable", "M12 adapter is disabled by feature flag")
        await require_module_scope(request, "m12", "repo.compare")
        try:
            return await adapter.compare(body.base_run_id, body.head_run_id)
        except ModuleUnavailable as exc:
            return {
                "status": "unavailable",
                "detail": str(exc.detail),
                "base_run_id": body.base_run_id,
                "head_run_id": body.head_run_id,
            }

    async def record_m12_scan(
        request: Request, repo: str, label: str | None, result: dict[str, Any]
    ) -> None:
        run_id = str(result.get("run_id", ""))
        await request.app.state.db.add_audit_event(
            tool="module.m12.scan",
            state="ok",
            run_id=run_id,
            inputs_summary=repo,
            decided_by="central",
        )
        history: list[Any] = []
        raw = await request.app.state.db.get_setting("m12_history")
        if raw:
            with suppress(ValueError):
                loaded = json.loads(raw)
                if isinstance(loaded, list):
                    history = loaded
        if any(isinstance(item, dict) and item.get("run_id") == run_id for item in history):
            return
        with suppress(Exception):
            await request.app.state.memories.remember(
                f"DevPilot scanned {repo}: {result.get('finding_count', 0)} finding(s).",
                source="devpilot",
            )
        history.insert(
            0,
            {
                "run_id": run_id,
                "repo": repo,
                "label": label,
                "finding_count": result.get("finding_count", 0),
                "created_at": datetime.now(UTC).isoformat(),
            },
        )
        await request.app.state.db.set_setting("m12_history", json.dumps(history[:20]))

    @api.post(
        "/api/modules/m12/scan/start", dependencies=[Depends(require_token), Depends(general_limit)]
    )
    async def module_m12_scan_start(
        request: Request,
        body: DevPilotScanRequest,
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> Any:
        """Start one M12 scan without waiting; the page polls and can cancel it."""
        adapter = M12Adapter(
            settings=request.app.state.settings,
            max_retries=request.app.state.settings.m12_max_retries,
        )
        if not adapter.enabled:
            raise APIError(503, "unavailable", "M12 adapter is disabled by feature flag")
        await require_module_scope(request, "m12", "repo.scan")
        key = idempotency_key or str(uuid4())
        try:
            return await adapter.start_scan(
                body.repo,
                label=body.label,
                idempotency_key=key,
                changed_only=body.changed_only,
                base_commit=body.base_commit,
                head_commit=body.head_commit,
            )
        except ModuleUnavailable as exc:
            return {
                "status": "unavailable",
                "detail": str(exc.detail),
                "repo": body.repo,
            }

    @api.get(
        "/api/modules/m12/tasks/{task_id}",
        dependencies=[Depends(require_token), Depends(general_limit)],
    )
    async def module_m12_task(request: Request, task_id: str) -> Any:
        adapter = M12Adapter(
            settings=request.app.state.settings,
            max_retries=request.app.state.settings.m12_max_retries,
        )
        if not adapter.enabled:
            raise APIError(503, "unavailable", "M12 adapter is disabled by feature flag")
        await require_module_scope(request, "m12", "repo.scan")
        try:
            body = await adapter.task_status(task_id)
        except ModuleUnavailable as exc:
            return {"status": "unavailable", "detail": str(exc.detail), "task_id": task_id}
        if isinstance(body, dict) and body.get("status") == "succeeded":
            output = body.get("output")
            if isinstance(output, dict) and output.get("run_id"):
                await record_m12_scan(request, str(output.get("repo", "")), None, output)
        return body

    @api.post(
        "/api/modules/m12/tasks/{task_id}/cancel",
        dependencies=[Depends(require_token), Depends(general_limit)],
    )
    async def module_m12_task_cancel(request: Request, task_id: str) -> Any:
        adapter = M12Adapter(
            settings=request.app.state.settings,
            max_retries=request.app.state.settings.m12_max_retries,
        )
        if not adapter.enabled:
            raise APIError(503, "unavailable", "M12 adapter is disabled by feature flag")
        await require_module_scope(request, "m12", "repo.scan")
        try:
            return await adapter.cancel_task(task_id)
        except ModuleUnavailable as exc:
            return {"status": "unavailable", "detail": str(exc.detail), "task_id": task_id}

    @api.post(
        "/api/modules/m12/scan", dependencies=[Depends(require_token), Depends(general_limit)]
    )
    async def module_m12_scan(
        request: Request,
        body: DevPilotScanRequest,
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> Any:
        """Central adapter proof: read-only M12 scan behind a feature flag."""
        adapter = M12Adapter(
            settings=request.app.state.settings,
            max_retries=request.app.state.settings.m12_max_retries,
        )
        if not adapter.enabled:
            await request.app.state.db.add_audit_event(
                tool="module.m12.scan", state="disabled", decided_by="central"
            )
            raise APIError(503, "unavailable", "M12 adapter is disabled by feature flag")
        await require_module_scope(request, "m12", "repo.scan")
        key = idempotency_key or str(uuid4())
        try:
            result = await adapter.scan(
                body.repo,
                label=body.label,
                idempotency_key=key,
                changed_only=body.changed_only,
                base_commit=body.base_commit,
                head_commit=body.head_commit,
            )
            await record_m12_scan(request, body.repo, body.label, result)
            return result
        except ModuleUnavailable as exc:
            await request.app.state.db.add_audit_event(
                tool="module.m12.scan",
                state="failed",
                inputs_summary=body.repo,
                decided_by="central",
            )
            # Graceful fallback: keep the request successful and report the outage.
            return {
                "status": "unavailable",
                "detail": str(exc.detail),
                "repo": body.repo,
            }

    @api.post(
        "/api/modules/m12/scan/stream",
        dependencies=[Depends(require_token), Depends(general_limit)],
    )
    async def module_m12_scan_stream(
        request: Request,
        body: DevPilotScanRequest,
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> StreamingResponse:
        """Pass scan progress events through from M12 so the page can watch a long scan."""
        adapter = M12Adapter(
            settings=request.app.state.settings,
            max_retries=request.app.state.settings.m12_max_retries,
        )
        if not adapter.enabled:
            raise APIError(503, "unavailable", "M12 adapter is disabled by feature flag")
        await require_module_scope(request, "m12", "repo.scan")
        key = idempotency_key or str(uuid4())
        payload: dict[str, Any] = {"repo": body.repo}
        if body.label is not None:
            payload["label"] = body.label
        if body.changed_only:
            payload["changed_only"] = True
        if body.base_commit and body.head_commit:
            payload["base_commit"] = body.base_commit
            payload["head_commit"] = body.head_commit

        async def remember(event: dict[str, Any]) -> None:
            kind = event.get("type")
            if kind == "done":
                output = event.get("output")
                if isinstance(output, dict) and output.get("run_id"):
                    repo_name = str(output.get("repo") or body.repo)
                    await record_m12_scan(request, repo_name, body.label, output)
            elif kind == "error":
                await request.app.state.db.add_audit_event(
                    tool="module.m12.scan",
                    state="failed",
                    inputs_summary=body.repo,
                    decided_by="central",
                )

        async def cancel_task(task_id: str) -> Any:
            return await adapter.cancel_task(task_id)

        async def events() -> AsyncIterator[str]:
            try:
                async for chunk in _relay_stream(
                    adapter.stream_execute("repo.scan", payload, idempotency_key=key),
                    on_event=remember,
                    on_cancel=cancel_task,
                ):
                    yield chunk
            except ModuleUnavailable as exc:
                with suppress(Exception):
                    await request.app.state.db.add_audit_event(
                        tool="module.m12.scan",
                        state="failed",
                        inputs_summary=body.repo,
                        decided_by="central",
                    )
                error = {
                    "type": "error",
                    "task_id": None,
                    "error": {
                        "code": "unavailable",
                        "message": str(exc.detail),
                        "request_id": key,
                    },
                }
                yield f"data: {json.dumps(error)}\n\n"
            except Exception:
                error = {
                    "type": "error",
                    "task_id": None,
                    "error": {
                        "code": "internal_error",
                        "message": "the stream failed",
                        "request_id": key,
                    },
                }
                yield f"data: {json.dumps(error)}\n\n"

        return StreamingResponse(
            events(),
            media_type="text/event-stream",
            headers={"X-Request-ID": key, "Cache-Control": "no-cache"},
        )

    app.include_router(api)
    module_router_deps = [Depends(require_token), Depends(general_limit)]
    app.include_router(module_api_router, dependencies=module_router_deps)
    if os.environ.get("SKYLAR_ENABLE_MCP") == "1":
        from skylar_api.mcp import router as mcp_router

        app.include_router(mcp_router, dependencies=module_router_deps)

    @app.get("/")
    def index() -> FileResponse:
        """The built app when it exists, else the walking-skeleton page.

        Public on purpose: the page holds no data, and the token field it shows
        has to load before a token can be sent.
        """
        return FileResponse(_web_page() or STATIC_DIR / "index.html")

    @app.get("/{path:path}", include_in_schema=False)
    def built_file(path: str) -> FileResponse:
        """Serve a file the React build produced, such as `/assets/index-*.js`.

        Registered after the API routes, so a real endpoint always wins. There is
        no catch-all page fallback: the app has no client-side routes yet, and a
        miss must stay the JSON 404 the API contract promises rather than turn a
        typo in a fetch into a successful HTML response.
        """
        candidate = (WEB_DIST / path).resolve()
        if candidate.is_file() and WEB_DIST.resolve() in candidate.parents:
            return FileResponse(candidate)
        raise APIError(404, "not_found", f"no route for /{path}")

    return app


def _web_page() -> Path | None:
    """The built React page, or None until `npm run build` has produced it."""
    page = WEB_DIST / "index.html"
    return page if page.is_file() else None
