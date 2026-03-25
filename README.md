# Bank Branch API

A clean, production-ready REST API built with **FastAPI** that lets you query Indian bank and branch data by name, city, state, or IFSC code.

## Tech Stack

| Layer | Choice |
|---|---|
| Framework | FastAPI |
| ORM | SQLAlchemy 2.0 |
| Validation | Pydantic v2 |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Deps | uv + pyproject.toml |
| Testing | pytest + httpx |

## Project Structure

```
bank-api/
├── app/
│   ├── config.py        # Env-based settings (pydantic-settings)
│   ├── database.py      # Engine, session, get_db dependency
│   ├── models.py        # SQLAlchemy ORM models (Bank, Branch)
│   ├── schemas.py       # Pydantic request/response schemas
│   ├── main.py          # App entrypoint, middleware, router registration
│   └── routers/
│       ├── banks.py     # /banks endpoints
│       └── branches.py  # /branches endpoints
├── tests/
│   └── test_api.py      # Full test suite (in-memory SQLite)
├── seed.py              # Sample data seeder
├── pyproject.toml       # Dependencies (managed by uv)
└── .env.example
```

## Quick Start

```bash
# 1. Clone and enter the project
git clone https://github.com/Abhijeetsingh0022/bank-api.git
cd bank-api

# 2. Create venv + install all dependencies (one command)
uv sync --extra dev

# 3. Configure environment
cp .env.example .env          # edit if needed

# 4. Seed sample data
uv run python seed.py

# 5. Run the server
uv run uvicorn app.main:app --reload
```

Open **http://localhost:8000/docs** for the interactive Swagger UI.

## API Endpoints

### Banks

| Method | Endpoint | Description |
|---|---|---|
| GET | `/banks` | List all banks (paginated) |
| GET | `/banks/{id}` | Get bank by numeric ID |
| GET | `/banks/{id}/branches` | Get all branches of a bank |
| GET | `/banks/search?q=...` | Search banks by name |

### Branches

| Method | Endpoint | Description |
|---|---|---|
| GET | `/branches` | List branches (filter by `state` / `city`) |
| GET | `/branches/{ifsc}` | Get branch by IFSC code (case-insensitive) |

### Health

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Liveness probe |

### Example Requests

```bash
# Get all branches in Maharashtra
curl "http://localhost:8000/branches?state=Maharashtra"

# Look up an IFSC code
curl "http://localhost:8000/branches/SBIN0000001"

# Search banks by name
curl "http://localhost:8000/banks/search?q=HDFC"
```

## Running Tests

```bash
uv run pytest tests/ -v
```

Tests use an in-memory SQLite database — no activation or setup required.

## Production Deployment (PostgreSQL)

Set `DATABASE_URL` in your environment:

```
DATABASE_URL=postgresql://user:password@host:5432/bankdb
```

The app will automatically use PostgreSQL without any code changes.

## Design Decisions

- **Eager loading** (`joinedload`) on branch queries avoids N+1 database hits.
- **Pagination** on all list endpoints (`skip` / `limit`) prevents large payload responses.
- **Case-insensitive IFSC lookup** via `.upper()` normalization.
- **`lifespan`** context manager (FastAPI's recommended startup hook) handles table creation.
- **Dependency injection** via `Depends(get_db)` keeps route handlers thin and testable.

## Time Taken

Approximately **3–4 hours**
