# Enterprise E-Commerce Backend

Modular monolith e-commerce backend built with Python 3.13, FastAPI, async SQLAlchemy 2.1+, PostgreSQL, Redis, and Alembic.

## Required Dependencies & Tools

- **Python 3.13+** (managed automatically by `uv` via `.python-version`)
- **[`uv`](https://docs.astral.sh/uv/)** — Python package and virtual environment manager (reads `pyproject.toml` and `uv.lock`)
- **Docker & Docker Compose** — runs the required backing services locally:
  - **PostgreSQL 16** (primary database)
  - **Redis 7** (rate limiting, caching, worker broker)
  - **Mailpit** (local SMTP email testing UI)
  - **MinIO** (S3-compatible local object storage)

## Virtual Environment & Dependency Setup

1. **Create `.venv` and install all locked dependencies:**
   ```bash
   uv sync --locked
   ```
   This creates a `.venv` directory in the project root, installs Python 3.13 if needed, and installs all runtime and dev dependencies from `uv.lock`.

2. **Using the virtual environment:**
   - **Option A (Recommended):** Prefix commands with `uv run` (no manual activation needed):
     ```bash
     uv run uvicorn ecommerce.main:app --reload --host 0.0.0.0 --port 8000
     ```
   - **Option B (Manual activation):**
     - **Windows (PowerShell):**
       ```powershell
       .\.venv\Scripts\Activate.ps1
       ```
     - **Linux / macOS:**
       ```bash
       source .venv/bin/activate
       ```
     Once activated, you can run `uvicorn`, `alembic`, `pytest`, `ruff`, and `pyright` directly.

## Environment, Infrastructure & Migrations

1. **Create your local `.env` file:**
   ```bash
   cp .env.example .env
   ```
   The defaults in `.env.example` match the local Docker Compose services.

2. **Start backing services (PostgreSQL, Redis, Mailpit, MinIO):**
   ```bash
   make up
   # or without make:
   docker compose -f deploy/compose/docker-compose.yml up -d
   ```

3. **Run database migrations:**
   ```bash
   make migrate
   # or without make:
   uv run alembic upgrade head
   ```

## Running the Server

Start the FastAPI development server with auto-reload:

```bash
make dev
# or:
uv run uvicorn ecommerce.main:app --reload --host 0.0.0.0 --port 8000
```

- **Swagger UI (non-production):** `http://localhost:8000/docs`
- **Liveness probe:** `http://localhost:8000/health/live`
- **Readiness probe (DB + Redis):** `http://localhost:8000/health/ready`

## Checks & Tests

```bash
make check                      # ruff, pyright, import-linter, pytest
uv run pytest -m "unit or api"  # run unit and API tests without Docker
uv run pytest                   # run full test suite (requires Docker/Postgres)
```
