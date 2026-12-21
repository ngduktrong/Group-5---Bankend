# Group 5 Backend

FastAPI backend for feedback and topic management.

## Requirements

- Python 3.11+
- PostgreSQL
- Git

## 1. Clone and switch to the target branch

```powershell
git clone https://github.com/ngduktrong/Group-5---Bankend.git
cd Group-5---Bankend
git fetch --all --prune
git switch develop
git pull --ff-only origin develop
```

To work on an existing remote feature branch:

```powershell
git switch -c <feature-branch> --track origin/<feature-branch>
```

List available remote branches:

```powershell
git branch -r
```

## 2. Create and activate a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks script execution:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Configure environment variables

Create the local `.env` file:

```powershell
Copy-Item .env.example .env
```

Update `.env` with the local PostgreSQL password and database name:

```env
DATABASE_URL=postgresql+psycopg://postgres:<POSTGRES_PASSWORD>@localhost:5432/feedback
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
LLM_API_KEY=
LLM_MODEL=
```

Replace `<POSTGRES_PASSWORD>` with the local PostgreSQL password. Do not commit `.env` or real credentials.

`VITE_API_URL` is a frontend environment variable, not a backend variable. In the React repository, set:

```env
VITE_API_URL=http://127.0.0.1:8000
```

If the URL contains a password with reserved characters, percent-encode them (`@` -> `%40`, `#` -> `%23`, `/` -> `%2F`, `:` -> `%3A`, `%` -> `%25`).

## 4. Create the PostgreSQL database

Start PostgreSQL, then create the `feedback` database:

```sql
CREATE DATABASE feedback;
```

Using `psql`:

```powershell
psql -U postgres -c "CREATE DATABASE feedback;"
```

If the database already exists, ignore the duplicate-database error.

Verify the effective database driver:

```powershell
python -c "from app.core.config import settings; from sqlalchemy.engine import make_url; print(make_url(settings.DATABASE_URL).drivername)"
```

Expected output:

```text
postgresql+psycopg
```

If an existing process environment overrides `.env`, clear the session variable:

PowerShell:

```powershell
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
```

CMD:

```bat
set DATABASE_URL=
```

## 5. Run migrations

```powershell
python -m alembic upgrade head
python -m alembic current
```

Expected `alembic current` output includes the current head, for example:

```text
27f463189b6d (head)
```

## 6. Start the API

```powershell
python -m uvicorn app.main:app --reload
```

- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI: `http://127.0.0.1:8000/openapi.json`
- Health: `http://127.0.0.1:8000/health`

## 7. Verify

```powershell
curl.exe http://127.0.0.1:8000/health
python -m pytest -q
```

From Swagger, create feedback with only request fields:

```json
{
  "content": "API check feedback"
}
```

Do not send `id`, `created_at`, or `updated_at` in the request body; those fields belong to the response.

## CORS

The backend allows React development origins on ports 5173 and origins configured by `CORS_ORIGINS`. Deployment requires the real frontend domain to be added.
