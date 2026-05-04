# Inforce Chat API

REST API for chatting with OpenAI models with conversation history, token usage tracking, and cost calculation.

## Tech Stack

- **Python 3.12** + **FastAPI** (async)
- **PostgreSQL 16** + **SQLAlchemy** (async) + **Alembic** (migrations)
- **OpenAI API** (chat completions)
- **Pydantic** (data validation)
- **Docker Compose** (recommended for local run)

## Architecture

Layered Architecture with Service Layer pattern:

```
app/
├── api/            # FastAPI routers (endpoints)
├── core/           # Config, database, exceptions
├── models/         # SQLAlchemy ORM models
├── repositories/   # Database CRUD operations
├── schemas/        # Pydantic request/response models
├── services/       # Business logic (chat, OpenAI, cost)
└── static/         # Frontend (HTML/CSS/JS)
```

## Setup & Run (Docker — recommended)

### 1. Clone the repository

```bash
git clone https://github.com/dmytroshka-rm/Inforce_task.git
cd Inforce_task
```

### 2. Create `.env` file

From the project root, copy the example file:

```bash
cp .env.example .env
```

On **Windows (PowerShell)**:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set at least:

- `OPENAI_API_KEY` — your OpenAI API key
- `OPENAI_MODEL` — e.g. `gpt-4o-mini`

Leave Postgres and `DATABASE_URL` as in `.env.example` when using Docker Compose (host `db` inside the network).

### 3. Start Docker Desktop

Make sure **Docker Desktop** is running so the Docker engine is available.

### 4. Run with Docker Compose

```bash
docker compose up --build
```

### 5. Run database migrations

After the `app` and `db` containers are up, in a **second** terminal:

```bash
docker compose exec app alembic upgrade head
```

### 6. Open the app

- **Chat UI**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Stop the stack: `Ctrl+C` in the compose terminal, or `docker compose down` if you used detached mode.

---

## Run locally (without Docker)

Use **Python 3.12** (same as the `Dockerfile`). Newer versions (e.g. 3.14 on Windows) often fail to install **asyncpg** without Microsoft C++ Build Tools.

1. Install [Python 3.12](https://www.python.org/downloads/) (or `py install 3.12` if your Windows `py` launcher supports it).
2. Start PostgreSQL yourself and point `.env` at it:
   - Set `POSTGRES_HOST=localhost` (not `db`).
   - Set `DATABASE_URL` to use `localhost` as the host (see `.env.example` pattern).
3. From the project root:

```bash
python -m venv .venv
```

Activate the venv (Windows PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies and migrate:

```bash
pip install -r requirements.txt
alembic upgrade head
```

Start the API (use `python -m uvicorn` so you do not depend on the `Scripts` folder being on `PATH`):

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## Tests

With the venv activated and dependencies installed:

```bash
pytest
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/sessions` | Create a new chat session |
| `GET` | `/api/sessions` | List all sessions |
| `GET` | `/api/sessions/{id}` | Get session history with total cost |
| `POST` | `/api/sessions/{id}/messages` | Send a message and get AI response |
| `DELETE` | `/api/sessions/{id}` | Delete a session |

### Example: Create a session

```bash
curl -X POST http://localhost:8000/api/sessions \
  -H "Content-Type: application/json" \
  -d '{"title":"My Chat","model_name":"gpt-4o-mini"}'
```

On Windows **PowerShell**, `curl` is often an alias; use `curl.exe` or `Invoke-RestMethod` if quoting fails.

### Example: Send a message

```bash
curl -X POST http://localhost:8000/api/sessions/{session_id}/messages \
  -H "Content-Type: application/json" \
  -d '{"content":"Hello! How are you?"}'
```

## Supported Models

gpt-5.5, gpt-5.4, gpt-5.4-mini, gpt-5.4-nano, gpt-5, gpt-5-mini, gpt-4.1, gpt-4.1-mini, gpt-4.1-nano, gpt-4o, gpt-4o-mini, o3, o4-mini, and more.

## Environment Variables

Copy `.env.example` to `.env` and fill all values. There are no in-repo defaults for secrets or DB URLs.

| Variable | Description |
|----------|-------------|
| `POSTGRES_USER` | PostgreSQL user |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `POSTGRES_DB` | Database name |
| `POSTGRES_HOST` | DB host (`db` in Docker Compose, `localhost` when running the app on the host) |
| `POSTGRES_PORT` | Database port |
| `DATABASE_URL` | Full async SQLAlchemy URL (`postgresql+asyncpg://...`) |
| `OPENAI_API_KEY` | OpenAI API key |
| `OPENAI_MODEL` | Default / fallback model name for the OpenAI client |

