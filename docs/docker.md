# Running SKYLAR in Docker

The stack is built for a laptop that is already busy: one API process, one worker,
a capped CPU share, a capped memory share and a capped log file. PostgreSQL runs
next to it in its own small container. Ollama is **not** started here: the API
talks to the Ollama already running on your computer, so the models are not
downloaded or loaded twice.

`README-DOCKER.md` covers the rest: building and scanning the image, pushing to
Docker Hub, and deploying the same image to Docker Desktop's Kubernetes cluster
from `k8s/`.

## Before the first start

The API refuses to start without an access token. Put one in `.env` (git-ignored):

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"   # make one
cp .env.example .env                                            # then paste it in
```

Set at least `SKYLAR_ACCESS_TOKEN`. `POSTGRES_PASSWORD` is optional in the compose
file (it defaults to a local-only value) but worth setting once you care about the
data.

## Commands

```bash
docker compose up -d --build   # build the image, start the database and the API
docker compose logs -f api     # follow the API log
docker compose ps              # is it healthy?
docker compose down            # stop it; both volumes are kept
```

The page is at <http://127.0.0.1:8000>. `make up` and `make down` do the same
thing on any machine that has `make`.

Checked on 22 Nov 2026: a real `llama3.2:1b` answer streamed from the host's
Ollama through the container, the question and answer were stored in PostgreSQL,
a request without the token returned 401, and the history survived
`docker compose restart api`.

## What keeps it light

| Choice | Why |
|---|---|
| One uvicorn worker, no `--reload` | A second worker doubles idle CPU and RAM; file watching costs CPU forever |
| `cpus: 1.0`, `mem_limit: 512m` (API) | The rest of the laptop stays responsive even if a request goes wrong |
| `cpus: 0.5`, `mem_limit: 256m` (database) | One person does not need a server-sized PostgreSQL |
| `shared_buffers=64MB`, `max_connections=20` | PostgreSQL's defaults assume a much bigger machine |
| Multi-stage build | Compilers and uv stay out of the final image |
| `uv sync --no-dev --all-packages` | Dev tools are not shipped; the root is a virtual project, so the workspace members must be named |
| BuildKit wheel cache mount | Rebuilds reuse downloaded wheels instead of the network |
| `UV_COMPILE_BYTECODE=1` | `.pyc` files are made at build time, not on every start |
| `MALLOC_ARENA_MAX=2` | Keeps resident memory flat instead of growing per thread |
| `PYTHONUNBUFFERED=1` | Streamed tokens reach the page immediately |
| Named volume for PostgreSQL | A database on a Windows bind mount is much slower |
| `max-size: 10m`, `max-file: 3` | A runaway log cannot fill the disk |
| Non-root `skylar` user | A compromised process cannot write outside `/app` |

## Ollama

The container is not where the model lives. It calls the Ollama already running
on the laptop:

```text
container  ->  host.docker.internal:11434  ->  Ollama on Windows
```

That means no second copy of `llama3.2:1b` and no extra model held in memory.
`OLLAMA_BASE_URL` inside the container is therefore **not** read from `.env`
(where it says `127.0.0.1`, which would mean the container itself). Set
`SKYLAR_DOCKER_OLLAMA_URL` in your shell or `.env` to point somewhere else:

```bash
SKYLAR_DOCKER_OLLAMA_URL=http://192.168.1.20:11434 docker compose up -d
```

## Settings and secrets

`docker-compose.yml` reads `.env` when the file exists, so `SKYLAR_ACCESS_TOKEN`,
`SKYLAR_PROVIDER` and the cloud keys work exactly as they do locally. `.env` is
excluded from the image by `.dockerignore`; it is passed as environment variables
at run time, never copied in.

## Where the data is

PostgreSQL lives in the named volume `skylar-db`, mounted at
`/var/lib/postgresql/data` inside the database container. The `workspace/` folder
(the only place file tools may touch) is bind-mounted from the project so you can
see those files on the laptop.

```bash
docker compose exec db psql -U skylar -d skylar -c '\dt'   # list the tables
docker compose exec db psql -U skylar -d skylar           # an SQL prompt
docker compose down -v                                    # delete the data too
```

The database is not published on a host port: only the API can reach it, over the
compose network. Files in `./data` from running the API locally are not copied
into the volume; the container starts with its own database.

## Migrations

The API image runs `alembic upgrade head` in `apps/api/entrypoint.sh` before
uvicorn, so a fresh volume gets its tables before the first request. Locally the
same thing is:

```bash
uv run python scripts/tasks.py migrate
```

`uv run python scripts/tasks.py run` runs the migration first, then starts the
API on `127.0.0.1:8000`.

## Checking a build without starting it

```bash
docker compose config      # validates the compose file
docker build -t skylar-api:local .
```

Both need Docker Desktop running. The Docker CLI alone is not enough: the
daemon must be up (`docker info` should print a server version).

## Not in the container yet

The React interface (Phase 5) is not built. The container serves the small test
page that `apps/api` ships with, plus the JSON API. Docker Desktop itself is only
needed for the database and the container check; `tasks.py check` and the tests
run without it.
