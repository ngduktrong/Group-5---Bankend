# Group 5 Backend

FastAPI backend for feedback and topic management.

## API theo giao diện vai trò

- **Thực tập sinh:** `POST /api/v1/feedbacks/intern` với body
  `{"content":"Nội dung góp ý"}`. Backend tự chạy `classify(content)` và lưu
  chủ đề cùng nguồn phân loại (`classified`).
- **Ban quản lý:** `GET /api/v1/feedbacks/management` trả tất cả góp ý theo
  thời gian mới nhất trước, kèm chủ đề và thời gian tạo/cập nhật.
- **Owner:** `GET /api/v1/feedbacks/owner/by-topic?topic=<chủ đề>` trả góp ý
  thuộc chủ đề người dùng chọn.

Các route chung cũ (`POST /api/v1/feedbacks`,
`GET /api/v1/feedbacks/by-topic`) vẫn được giữ để tương thích. Frontend nên
đặt `VITE_API_URL` là origin backend và gọi đúng role route ở trên.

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

For local development with a shared Neon database, set `DATABASE_URL` in the
backend `.env` to the Neon connection string supplied by the team. The URL
should use the `postgresql+psycopg` SQLAlchemy driver:

```env
DATABASE_URL=postgresql+psycopg://<USER>:<PASSWORD>@<HOST>/<DATABASE>?sslmode=require
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174
LLM_API_KEY=
LLM_MODEL=
```

Do not commit `.env` or real credentials. Neon connection strings from chat or
screenshots should be considered exposed and the database password should be
rotated.

For fully local PostgreSQL instead:

```env
DATABASE_URL=postgresql+psycopg://postgres:<POSTGRES_PASSWORD>@localhost:5432/feedback
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174
LLM_API_KEY=
LLM_MODEL=
```

`VITE_API_URL` is a frontend environment variable, not a backend variable. In the React repository, set:

```env
VITE_API_URL=http://127.0.0.1:8000
```

If the URL contains a password with reserved characters, percent-encode them (`@` -> `%40`, `#` -> `%23`, `/` -> `%2F`, `:` -> `%3A`, `%` -> `%25`).

## 4. Database

The standard team configuration uses PostgreSQL/Neon or local PostgreSQL.
When using local PostgreSQL, create the `feedback` database:

```powershell
psql -U postgres -c "CREATE DATABASE feedback;"
```

If the database already exists, ignore the duplicate-database error.

Verify the effective database driver:

```powershell
python -c "from app.core.config import settings; from sqlalchemy.engine import make_url; print(make_url(settings.DATABASE_URL).drivername)"
```

For PostgreSQL/Neon the expected result is:

```text
postgresql+psycopg
```

SQLite is not the standard shared configuration for this PostgreSQL-oriented
project; use PostgreSQL/Neon for consistent migrations and data.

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


# Quy ước làm việc nhóm 

> Tài liệu dùng để thống nhất cách phối hợp và phát triển dự án . 

## 1. Thành viên và phân công công việc

| Thành viên | Vai trò phụ trách | Công việc chính | Backup/Phối hợp |
|---|---|---|---|
| `[Nguyễn Đức Trọng]` | Điều phối / Backend | Theo dõi tiến độ, thống nhất API và review tích hợp | `[Hà Đức Thắng - Quân - Phong - Trang ]` |
| `[Nguyễn Đức Trọng ]` | API / nghiệp vụ | Router, service, schema và xử lý góp ý/chủ đề | `[Hà Đức Thắng]` |
| `[Nguyễn Đức Trọng ]` | Database | Model, repository, migration Alembic và seed dữ liệu | `[Đào Thu Trang]` |
| `[Đào Thu Trang]` | Kiểm thử / tài liệu | Test API, dữ liệu đánh giá, hướng dẫn chạy và API docs | `[Nguyễn Anh Quân ]` |
| `[Nguyễn Đức Trọng ]` | Tích hợp / vận hành | Cấu hình môi trường, CORS, hỗ trợ tích hợp frontend và rà soát triển khai | `[Hà Đức Thắng - Phong - Quân ]` |

### Nguyên tắc phân công

- Mỗi đầu việc có một người chịu trách nhiệm chính và đầu ra kiểm tra được.
- Năm vai trò trên là gợi ý phân chia; nhóm có thể đổi người phụ trách theo năng lực và khối lượng thực tế, nhưng cần ghi rõ người chịu trách nhiệm cho từng đầu việc.
- Người phụ trách cập nhật trạng thái trên công cụ quản lý công việc của nhóm và báo sớm khi có vướng mắc.
- Thay đổi API, schema hoặc migration cần thông báo cho thành viên frontend và người phụ trách database.
- Thành viên review code cần hiểu thay đổi và kiểm tra ảnh hưởng trước khi duyệt.

## 2. Quy tắc Git và quy trình làm việc

### Nhánh

- `main`: phiên bản ổn định, sẵn sàng trình diễn hoặc phát hành.
- `develop`: nhánh tích hợp công việc của sprint.
- Nhánh tính năng tạo từ `develop`, đặt tên theo dạng:
  - `feature/mã/<mo-ta-ngan>` — tính năng mới.
  - `fix/mã/<mo-ta-ngan>` — sửa lỗi.
  - `docs/mã/<mo-ta-ngan>` — tài liệu.
  - `test//mã<mo-ta-ngan>` — kiểm thử.

Ví dụ: `feature/CN-001-0001/filter-feedback-by-topic`.

### Luồng làm việc

1. Cập nhật `develop` trước khi bắt đầu: `git switch develop` rồi `git pull --ff-only origin develop`.
2. Tạo nhánh công việc từ `develop`.
3. Commit các thay đổi nhỏ, tập trung vào một mục đích; không commit `.env`, mật khẩu, token hoặc dữ liệu nhạy cảm.
4. Trước khi push, cập nhật nhánh với `develop`, xử lý xung đột và kiểm tra thay đổi.
5. Push nhánh và tạo Pull Request vào `develop`; mô tả mục đích, cách kiểm tra và ảnh hưởng API/database.
6. Nhờ ít nhất một thành viên khác review. Chỉ merge sau khi review và các kiểm tra cần thiết đạt.
7. Xóa nhánh đã merge nếu không còn dùng.

### Quy tắc commit

Viết ngắn gọn, dùng động từ và nêu phạm vi thay đổi. Có thể dùng tiền tố:

- `feat:` thêm chức năng.
- `fix:` sửa lỗi.
- `docs:` cập nhật tài liệu.
- `test:` thêm hoặc chỉnh test.
- `refactor:` tổ chức lại code, không đổi hành vi.
- `chore:` cấu hình hoặc công việc bảo trì.

Ví dụ: `feat: add feedback topic filter`.

## 3. Công nghệ sử dụng

| Nhóm | Công nghệ | Vai trò trong backend |
|---|---|---|
| Ngôn ngữ | Python 3.11+ | Ngôn ngữ phát triển backend |
| Web framework | FastAPI | Xây dựng REST API, dependency injection và OpenAPI/Swagger |
| Validation / settings | Pydantic, pydantic-settings | Kiểm tra request/response và đọc cấu hình môi trường |
| ORM / database | SQLAlchemy 2.x | Khai báo model và truy vấn dữ liệu |
| Cơ sở dữ liệu | SQLite khi chạy local; PostgreSQL/Neon theo cấu hình nhóm | Lưu góp ý và chủ đề |
| Migration | Alembic | Quản lý thay đổi schema database theo phiên bản |
| ASGI server | Uvicorn | Chạy ứng dụng FastAPI |
| Kiểm thử | pytest, HTTPX / FastAPI TestClient | Kiểm thử API và logic backend |
| Driver PostgreSQL | psycopg 3 | Kết nối PostgreSQL |
| Quản lý mã nguồn | Git và GitHub | Branch, review và tích hợp thay đổi |

Repo có module chuẩn bị cho phân loại từ khóa và LLM, nhưng luồng tạo góp ý hiện chưa tích hợp phân loại tự động. Chỉ ghi nhận đây là công nghệ sử dụng chính thức khi nhóm đã triển khai và xác nhận cấu hình.

## 4. Coding convention

### Python

- Theo PEP 8; dùng 4 dấu cách để thụt lề, không dùng tab.
- Tên module và hàm dùng `snake_case`; class dùng `PascalCase`; hằng số dùng `UPPER_SNAKE_CASE`.
- Ưu tiên type hint cho tham số và giá trị trả về của hàm.
- Tách trách nhiệm theo cấu trúc hiện có: `routers` xử lý HTTP, `services` xử lý nghiệp vụ, `repositories` truy cập dữ liệu, `models` khai báo bảng, `schemas` kiểm tra dữ liệu vào/ra.
- Dùng dependency `get_db` để nhận SQLAlchemy session trong endpoint; không tạo kết nối database rải rác trong router.
- Validate và chuẩn hóa dữ liệu ở schema hoặc lớp nghiệp vụ phù hợp; trả lỗi HTTP có mã trạng thái và thông điệp rõ ràng.
- Không đưa bí mật hoặc thông tin cá nhân vào log, code, test fixture hay commit.

### API và dữ liệu

- Endpoint phiên bản mới đặt dưới `/api/v1`; giữ route tương thích chỉ khi còn cần cho tích hợp hiện tại.
- Dùng schema Pydantic riêng cho request và response; không trả trực tiếp dữ liệu nội bộ ngoài hợp đồng API.
- Dùng mã trạng thái nhất quán: `200` đọc thành công, `201` tạo thành công, `409` xung đột dữ liệu, `422` dữ liệu đầu vào không hợp lệ.
- Khi đổi schema database, tạo migration Alembic và mô tả ảnh hưởng trong Pull Request.
- Seed phải có thể chạy lại an toàn, tránh tạo bản ghi trùng.

### Tài liệu và kiểm tra thay đổi

- Tài liệu API phải khớp với route, schema, giới hạn validation và response hiện tại.
- Khi thay đổi hành vi API hoặc nghiệp vụ, cập nhật test tương ứng.
- Trước khi mở Pull Request, chạy các kiểm tra dự án đã thống nhất và ghi kết quả trong mô tả PR.
- Giữ UTF-8 cho source code và tài liệu tiếng Việt để tránh lỗi hiển thị dấu.

## 5. Thông tin nhóm cần hoàn thiện

- Điền tên thật, vai trò và người phối hợp trong bảng phân công.
- Chốt người review mặc định và quy định số lượng phê duyệt PR.
- Chốt lệnh kiểm tra bắt buộc trước merge và cập nhật vào README hoặc cấu hình CI.
- Cập nhật bảng công nghệ nếu nhóm thay đổi database, framework hoặc bật phân loại tự động.

