# SKYLAR — one command per job.
# `make` does not exist on native Windows, so every target just calls the
# Python runner that works in any shell: uv run python scripts/tasks.py <task>
.PHONY: setup test lint typecheck format check run bench clean

setup:
	cd backend && uv run python scripts/tasks.py setup

test:
	cd backend && uv run python scripts/tasks.py test

lint:
	cd backend && uv run python scripts/tasks.py lint

typecheck:
	cd backend && uv run python scripts/tasks.py typecheck

format:
	cd backend && uv run python scripts/tasks.py format

check:
	cd backend && uv run python scripts/tasks.py check

run:
	cd backend && uv run python scripts/tasks.py run

bench:
	cd backend && uv run python scripts/tasks.py bench

clean:
	cd backend && uv run python scripts/tasks.py clean
