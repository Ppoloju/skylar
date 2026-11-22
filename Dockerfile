# syntax=docker/dockerfile:1.7
# The SKYLAR API in one small image.
#
# Two stages: everything that needs a compiler or the network happens in
# `builder`, and the final image only carries the finished virtualenv and the
# code. At run time there is a single worker and a single process, so the
# container does not compete with the laptop for CPU.

FROM python:3.12-slim AS builder

# Bytecode is compiled once here instead of on every start, the wheel cache is
# reused between builds, and uv is told never to download another Python.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_CACHE_DIR=/root/.cache/uv

COPY --from=ghcr.io/astral-sh/uv:0.11.19 /uv /uvx /bin/

WORKDIR /app

# The layout stays /app/packages and /app/apps/api because `core.config` finds
# the project root by walking up from its own file; prompts/ is read at start-up.
COPY pyproject.toml uv.lock README.md ./
COPY packages ./packages
COPY apps ./apps
COPY prompts ./prompts

# Dev tools are left out. --all-packages is required because the root is a
# virtual project: without it there is nothing to install once dev is excluded.
# The wheel cache is shared between builds through the BuildKit mount, so a
# rebuild after a code change does not hit the network.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --all-packages


FROM python:3.12-slim AS runtime

# The commit this image was built from, so /version can say what is running.
ARG SKYLAR_BUILD_SHA=dev
ENV SKYLAR_BUILD_SHA=${SKYLAR_BUILD_SHA}

# -B/-O style speed-ups: no .pyc writes at run time, unbuffered logs so the
# streaming route is not held back, and a small malloc arena count to keep the
# resident memory flat on a laptop.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MALLOC_ARENA_MAX=2 \
    PATH="/app/.venv/bin:$PATH" \
    SKYLAR_DATABASE=/app/data/skylar.db \
    WORKSPACE_DIR=/app/workspace

WORKDIR /app

RUN groupadd --system skylar \
    && useradd --system --gid skylar --home-dir /app --shell /usr/sbin/nologin skylar

COPY --from=builder --chown=skylar:skylar /app /app
RUN mkdir -p /app/data /app/workspace \
    && chmod +x /app/apps/api/entrypoint.sh \
    && chown -R skylar:skylar /app/data /app/workspace

USER skylar
EXPOSE 8000

# The health route needs the access token when one is set, so the check sends it.
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import os, urllib.request; token = os.environ.get('SKYLAR_ACCESS_TOKEN', ''); request = urllib.request.Request('http://127.0.0.1:8000/health', headers={'Authorization': f'Bearer {token}'} if token else {}); urllib.request.urlopen(request, timeout=3)"

# One worker on purpose: a second process would double the idle CPU and memory
# for a single-user assistant. No --reload, which would watch files forever.
# The entrypoint runs `alembic upgrade head` before uvicorn starts.
CMD ["/app/apps/api/entrypoint.sh"]
