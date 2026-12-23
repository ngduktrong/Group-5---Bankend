# Group 5 Backend

FastAPI backend for feedback and topic management.

## Requirements

- Python 3.11+
- SQLite (mặc định, không cần cài database server)
- PostgreSQL (tùy chọn khi nhóm đã có database server dùng chung)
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

Mặc định dùng SQLite. Không cần cài PostgreSQL trên máy thành viên. File
`feedback.db` sẽ được tạo tự động trong thư mục backend khi chạy migration.
Giữ cấu hình sau trong `.env`:

```env
DATABASE_URL=sqlite:///./feedback.db
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
LLM_API_KEY=
LLM_MODEL=
```

Nếu nhóm đã có PostgreSQL server dùng chung, có thể thay `DATABASE_URL` bằng
URL kết nối do người quản trị cung cấp. Không commit `.env` hoặc thông tin đăng nhập.

`VITE_API_URL` is a frontend environment variable, not a backend variable. In the React repository, set:

```env
VITE_API_URL=http://127.0.0.1:8000
```

If the URL contains a password with reserved characters, percent-encode them (`@` -> `%40`, `#` -> `%23`, `/` -> `%2F`, `:` -> `%3A`, `%` -> `%25`).

## 4. Database (SQLite mặc định)

SQLite không cần bước tạo database; file sẽ được tạo khi chạy migration.
Kiểm tra driver hiện tại:

Với PostgreSQL, dùng `psql` để tạo database:

```powershell
psql -U postgres -c "CREATE DATABASE feedback;"
```

If the database already exists, ignore the duplicate-database error.

Verify the effective database driver:

```powershell
python -c "from app.core.config import settings; from sqlalchemy.engine import make_url; print(make_url(settings.DATABASE_URL).drivername)"
```

Với cấu hình mặc định, kết quả là:

```text
sqlite
```

Nếu muốn dùng PostgreSQL, tạo database `feedback` trên server trước và đặt URL
được cấp vào `.env`. Có thể tạo database bằng `psql`:

```powershell
psql -U postgres -c "CREATE DATABASE feedback;"
```

Nếu biến môi trường của phiên PowerShell đang ghi đè `.env`, xóa biến đó:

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

Với SQLite, migration tạo file `feedback.db` tự động. Với PostgreSQL, server
phải chạy và database phải được tạo trước.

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

Run these commands from the backend repository root after activating `.venv`.
The backend `.env` configures the database and CORS; put `VITE_API_URL` in the
frontend repository's `.env`, not here.

From Swagger, create feedback with only request fields:

```json
{
  "content": "API check feedback"
}
```

Do not send `id`, `created_at`, or `updated_at` in the request body; those fields belong to the response.

## CORS

The backend allows the local React development origins and
`https://feedback-frontend.vercel.app` by default. Set `CORS_ORIGINS` in the
backend deployment environment to a comma-separated list of the exact frontend
origins, for example:

```env
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,https://feedback-frontend.vercel.app
```

Use the frontend URL as an origin (scheme and host, with a port only when
needed). Do not put the backend Render URL in `allow_origins`.
