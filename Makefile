.PHONY: install dev up down migrate revision test check lint fmt typecheck lint-imports

COMPOSE_FILE := deploy/compose/docker-compose.yml

install:
	uv sync --locked

dev:
	uv run uvicorn ecommerce.main:app --reload --host 0.0.0.0 --port 8000

up:
	docker compose -f $(COMPOSE_FILE) up -d

down:
	docker compose -f $(COMPOSE_FILE) down

migrate:
	uv run alembic upgrade head

revision:
	uv run alembic revision --autogenerate -m "$(m)"

test:
	uv run pytest

lint:
	uv run ruff check src tests
	uv run ruff format --check src tests

fmt:
	uv run ruff check --fix src tests
	uv run ruff format src tests

typecheck:
	uv run pyright

lint-imports:
	uv run lint-imports

check: lint typecheck lint-imports test
