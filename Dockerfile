# syntax=docker/dockerfile:1.7
# The SKYLAR API in one small image. `builder` installs the locked dependencies
# with uv; the final stage keeps only the virtualenv and the code, runs as UID
# 10001, and ships no known critical vulnerability.

# The React app is built once here. Node is not in the runtime image at all.
FROM node:24-alpine AS web

WORKDIR /web
COPY apps/web/package.json apps/web/package-lock.json ./
RUN npm ci
COPY apps/web ./
RUN npm run build


# Debian slim, not Alpine: faster-whisper needs ctranslate2, which publishes
# manylinux (glibc) wheels only — there is no musllinux build to install on Alpine.
FROM python:3.12-slim AS builder

# Bytecode is compiled once here, and files are copied rather than hard-linked
# across the cache mount. uv never downloads another Python.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_CACHE_DIR=/root/.cache/uv

RUN pip install --no-cache-dir "uv==0.11.19"

WORKDIR /app

# The layout stays /app/packages and /app/apps/api because `core.config` finds
# the project root by walking up from its own file; prompts/ is read at start-up.
COPY pyproject.toml uv.lock README.md ./
COPY packages ./packages
COPY apps ./apps
COPY prompts ./prompts

# Dev tools are left out. --all-packages is required because the root is a
# virtual project: without it there is nothing to install once dev is excluded.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --all-packages


FROM python:3.12-slim AS runtime

ARG SKYLAR_BUILD_SHA=dev
ENV SKYLAR_BUILD_SHA=${SKYLAR_BUILD_SHA} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Keep the base's packages at their patched builds, then add the one shared
# library ctranslate2 and onnxruntime need for their OpenMP runtime; Debian slim
# does not guarantee it. The apt lists are removed so they do not bloat the image.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Fixed UID/GID: the Kubernetes securityContext names the same number, and a
# numeric user needs no /etc/passwd lookup inside a read-only root filesystem.
RUN groupadd -g 10001 skylar \
    && useradd -u 10001 -g skylar -M -s /usr/sbin/nologin skylar

COPY --from=builder --chown=10001:10001 /app /app
# One origin: the API serves the built page at `/` (ADR-012).
COPY --from=web --chown=10001:10001 /web/dist /app/apps/web/dist
RUN chmod +x /app/apps/api/entrypoint.sh \
    && mkdir -p /app/data /app/workspace \
    && chown -R 10001:10001 /app/data /app/workspace

USER 10001:10001
EXPOSE 8000

# The health route needs the access token when one is set, so the check sends it.
# No curl in the image: Python's standard library is already there.
HEALTHCHECK --interval=30s --timeout=3s --start-period=15s --retries=3 \
    CMD python -c "import os, urllib.request; token = os.environ.get('SKYLAR_ACCESS_TOKEN', ''); request = urllib.request.Request('http://127.0.0.1:8000/health', headers={'Authorization': f'Bearer {token}'} if token else {}); urllib.request.urlopen(request, timeout=3)"

# One worker on purpose: a second process would double the idle CPU and memory
# for a single-user assistant. The entrypoint runs `alembic upgrade head` before
# uvicorn, and passes the JSON log config so Uvicorn's lines match the app's.
CMD ["/app/apps/api/entrypoint.sh"]
