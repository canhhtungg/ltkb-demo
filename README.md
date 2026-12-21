# TechSelect — Website trưng bày sản phẩm & bình luận (Django + DRF)

Dự án web trưng bày 2 sản phẩm kèm hệ thống bình luận và quản lý tài khoản, xây dựng bằng **Django** và **Django REST Framework (DRF)**, sử dụng **2 cơ sở dữ liệu SQLite tách biệt** (`db.sqlite3` cho `store` & hệ thống Django, `accounts.sqlite3` cho `accounts`) cùng middleware hỗ trợ giải nén body JSON `Content-Encoding: gzip`.

## Yêu cầu môi trường

- **Python 3.12+** (đã kiểm thử trên Python 3.13 trên Windows)
- **Git**
- (Khuyến nghị) [**uv**](https://docs.astral.sh/uv/) để cài gói nhanh hơn (script vẫn tự fallback sang `python -m venv` + `pip` nếu máy chưa cài `uv`)

## Cài đặt & chạy nhanh trên Windows (PowerShell)

```powershell
# 1. Clone repo
git clone https://github.com/canhhtungg/ltkb-demo.git
cd ltkb-demo

# 2. Thiết lập tự động (.venv, cài thư viện, tạo .env, migrate 2 DB, nạp dữ liệu mẫu)
.\setup.ps1

# 3. Khởi động server
.\run.ps1
```

Mở trình duyệt tại: `http://127.0.0.1:8000/`

> **Lưu ý PowerShell Execution Policy:** Nếu Windows chặn chạy file `.ps1`, bạn có thể chạy một lần cho phiên hiện tại:
> ```powershell
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
> .\setup.ps1
> ```

## Cài đặt thủ công (Windows CMD / PowerShell / macOS / Linux)

```powershell
# Tạo & kích hoạt môi trường ảo (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Cài dependencies
pip install -r requirements.txt

# Tạo file cấu hình môi trường
copy .env.example .env

# Migrate ĐỦ CẢ 2 DATABASE (quan trọng!)
python manage.py migrate --database=default
python manage.py migrate --database=accounts

# Nạp dữ liệu mẫu (2 sản phẩm kèm ảnh PNG + bình luận + tài khoản demo)
python manage.py seed_data
python manage.py seed_accounts

# Chạy server
python manage.py runserver
```

## Tài khoản mẫu & Quản trị

- **Tài khoản người dùng mẫu** (trong `accounts.sqlite3`):
  - Username: `demo`
  - Password: `Demo@12345`
- **Trang quản trị Django (`/admin/`)**:
  ```powershell
  .\.venv\Scripts\python.exe manage.py createsuperuser
  ```

## Kiến trúc & Endpoints chính

### Giao diện Web (HTML)
- `GET /` — Trang chủ trưng bày sản phẩm
- `GET/POST /san-pham/<id>/` — Chi tiết sản phẩm & gửi bình luận
- `POST/DELETE /binh-luan/<id>/` — Xóa bình luận của chính mình
- `GET/POST /dang-nhap/`, `/dang-ky/`, `/dang-xuat/` — Xác thực tài khoản
- `GET/POST/PUT/PATCH /tai-khoan/` — Xem & cập nhật thông tin tài khoản

### REST API (JSON / DRF — hỗ trợ `Content-Encoding: gzip`)
- `GET /api/products/?q=...` — Danh sách sản phẩm (hỗ trợ tìm kiếm theo tên)
- `GET /api/products/<id>/` — Chi tiết sản phẩm kèm bình luận
- `POST /api/products/<id>/comments/` — Tạo bình luận mới (yêu cầu đăng nhập)
- `DELETE /api/comments/<id>/` — Xóa bình luận của chính mình
- `POST /api/register/`, `/api/login/`, `/api/logout/` — Đăng ký / Đăng nhập / Đăng xuất
- `GET/PUT/PATCH /api/account/` — Xem & cập nhật tài khoản hiện tại

## Chạy Unit Tests

```powershell
.\.venv\Scripts\python.exe manage.py test -v 2
```

## Lưu ý bảo mật (Lab local)

Trong `config/settings.py`, `SESSION_COOKIE_HTTPONLY = False` được giữ nguyên để phục vụ mục đích học tập / kiểm thử cookie trên môi trường local. **Bắt buộc đổi lại thành `True`** nếu triển khai thực tế.

## Quy trình cộng tác Git cho nhóm

Các file `.venv/`, `.env`, `*.sqlite3`, và ảnh sinh tự động `media/products/*.png` đều đã được loại trừ trong `.gitignore` để tránh xung đột nhị phân.

```powershell
# Luôn kéo code mới nhất trước khi làm tính năng mới
git checkout main
git pull origin main

# Tạo nhánh riêng cho phần việc của bạn
git checkout -b feat/ten-tinh-nang

# Sau khi sửa & chạy test đạt:
git add .
git commit -m "feat: mo ta ngan gon thay doi"
git push -u origin feat/ten-tinh-nang
```

Sau đó mở **Pull Request** trên GitHub để nhóm review và merge vào `main`.
