# SKYLAR — one command per job.
# `make` does not exist on native Windows, so every target just calls the
# Python runner that works in any shell: uv run python scripts/tasks.py <task>
.PHONY: setup test lint typecheck format check run bench clean up down

setup:
	uv run python scripts/tasks.py setup

test:
	uv run python scripts/tasks.py test

lint:
	uv run python scripts/tasks.py lint

typecheck:
	uv run python scripts/tasks.py typecheck

format:
	uv run python scripts/tasks.py format

check:
	uv run python scripts/tasks.py check

run:
	uv run python scripts/tasks.py run

bench:
	uv run python scripts/tasks.py bench

clean:
	uv run python scripts/tasks.py clean

up:
	@test -f docker-compose.yml || { echo "docker-compose.yml arrives in Phase 4"; exit 1; }
	docker compose up -d

down:
	@test -f docker-compose.yml || { echo "docker-compose.yml arrives in Phase 4"; exit 1; }
	docker compose down
