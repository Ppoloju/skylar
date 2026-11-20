# SKYLAR — one command per job.
# These targets are written for the WSL/macOS shell. On Windows without `make`,
# run the `uv run ...` commands directly (see README.md).
.PHONY: setup test lint typecheck format run up down clean

setup:
	uv sync
	bash scripts/gitleaks.sh version
	uv run pre-commit install

test:
	uv run pytest

lint:
	uv run ruff check .
	uv run ruff format --check .

typecheck:
	uv run mypy

format:
	uv run ruff check --fix .
	uv run ruff format .

run:
	@echo "The API arrives in Phase 4. Until then use: make test / make lint / make typecheck"

up:
	@test -f docker-compose.yml || { echo "docker-compose.yml arrives in Phase 4"; exit 1; }
	docker compose up -d

down:
	@test -f docker-compose.yml || { echo "docker-compose.yml arrives in Phase 4"; exit 1; }
	docker compose down

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
