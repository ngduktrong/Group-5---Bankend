# Group 5 Backend

FastAPI backend for feedback and topic management.

## Setup

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Update `DATABASE_URL` in `.env`, then run migrations:

```powershell
alembic upgrade head
```

Start the API:

```powershell
uvicorn app.main:app --reload
```

API docs: `http://localhost:8000/docs`

## Tests

```powershell
pytest
```
