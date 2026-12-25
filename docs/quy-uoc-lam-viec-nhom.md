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
