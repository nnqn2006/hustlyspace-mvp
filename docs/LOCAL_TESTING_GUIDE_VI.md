# Hướng dẫn chạy và kiểm thử Hustlyspace MVP trên Windows PowerShell

Tài liệu này hướng dẫn chạy từng phần. Chưa cần tạo GitHub repo, Supabase project hay OpenAI API key ở giai đoạn đầu.

## 0. Giải nén và mở đúng thư mục

Giải nén ZIP. Ví dụ thư mục gốc là `D:\Hustlyspace_MVP_Repo_v1.0.1`.

Mở PowerShell:

```powershell
cd D:\Hustlyspace_MVP_Repo_v1.0.1
Test-Path .\backend\requirements.txt
Test-Path .\frontend\package.json
```

Cả hai lệnh phải trả về `True`.

## 1. Kiểm tra Python

```powershell
py -0p
```

Scaffold khuyến nghị Python 3.12 để tương thích dependency. Nếu đã có Python 3.12:

```powershell
py -3.12 -m venv backend\.venv
```

Nếu máy chỉ có bản Python khác, không cần xóa Python đang dùng. Có thể cài thêm Python 3.12 rồi chạy lại `py -0p`. Không dùng `py -3.12` nếu launcher không liệt kê phiên bản đó.

## 2. Tạo virtual environment và cài package backend

```powershell
cd .\backend
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

Nếu PowerShell chặn activate script, chạy trong cửa sổ PowerShell hiện tại:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Lệnh này chỉ đổi execution policy cho tiến trình PowerShell hiện tại.

`requirements.txt` là package ứng dụng (FastAPI, SQLAlchemy, PostgreSQL driver, OpenAI SDK...). `requirements-dev.txt` bổ sung công cụ test `pytest` cho môi trường phát triển.

## 3. Chạy unit tests đầu tiên

Vẫn ở thư mục `backend` và đang activate `.venv`:

```powershell
python -m pytest -q
```

Kỳ vọng: `2 passed`.

Hai test hiện tại kiểm tra hai nhánh của health endpoint:

- API vẫn trả lời khi chưa cấu hình database.
- Logic health endpoint trả trạng thái database connected khi engine giả lập chạy `SELECT 1` thành công.

Lưu ý: test thứ hai dùng fake engine, không chứng minh PostgreSQL thật đã chạy. Ta kiểm tra PostgreSQL thật ở bước 6.

## 4. Chạy FastAPI khi chưa kết nối PostgreSQL

Tạo file `.env` từ mẫu:

```powershell
Copy-Item .env.example .env
notepad .env
```

Trong `backend/.env`, để dòng sau trống trong lần chạy đầu:

```dotenv
DATABASE_URL=
```

Giữ các giá trị APP_ENV, APP_NAME, API_V1_PREFIX và CORS_ORIGINS mặc định. Chưa cần OpenAI key hay Supabase credentials.

Khởi động API:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Mở PowerShell thứ hai và chạy:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health | Format-List
```

Kỳ vọng có `status : ok`, `service : api`, `database : not_configured`.

Mở tiếp:

- `http://127.0.0.1:8000/docs` – Swagger UI để xem và gọi API.
- `http://127.0.0.1:8000/openapi.json` – API schema JSON.

Hiện tại scaffold chỉ có health endpoint. Chưa có API competitions, profile, matching hay AI; những phần đó sẽ được bổ sung sau.

Dừng server bằng `Ctrl + C` trong cửa sổ đang chạy Uvicorn.

## 5. Chạy frontend riêng (chưa tích hợp backend)

Mở PowerShell thứ ba, quay về repository root:

```powershell
cd ..\
cd ..\frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Mở URL Vite được in trong terminal, thường là `http://localhost:5173`.

Ở giai đoạn này frontend vẫn dùng prototype state/localStorage. Việc thấy frontend mở được không có nghĩa API đã được tích hợp.

Build kiểm tra frontend:

```powershell
npm run build
```

Kỳ vọng Vite kết thúc với thông báo build thành công và tạo thư mục `dist`.

## 6. Chạy PostgreSQL thật bằng Docker (sau khi đã pass bước 2–4)

Cần cài và mở Docker Desktop. Từ repository root:

```powershell
cd D:\Hustlyspace_MVP_Repo_v1.0.1
docker compose up -d db
docker compose ps
```

Đợi container database ở trạng thái running/healthy. Sửa `backend/.env` thành:

```dotenv
DATABASE_URL=postgresql+psycopg://hustlyspace:hustlyspace_dev@localhost:5432/hustlyspace
```

Khởi động lại Uvicorn từ thư mục `backend`:

```powershell
cd .\backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Ở cửa sổ PowerShell khác:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health | Format-List
```

Kỳ vọng `database : connected`. Nếu lỗi kết nối, kiểm tra `docker compose ps`, `docker compose logs db` và `DATABASE_URL`.

Dừng database khi không dùng:

```powershell
docker compose down
```

Lệnh trên không xóa volume dữ liệu. Không dùng `docker compose down -v` trừ khi thật sự muốn xóa database local.

## 7. Những điều chưa được triển khai ở baseline

- Chưa có SQLAlchemy models/Alembic migrations và chưa import Historical Data Pack vào DB.
- Chưa có Supabase Auth hoặc phân quyền user thật.
- Chưa có competition/profile/matching/preparation endpoints.
- Chưa có OpenAI calls. Cài OpenAI SDK không có nghĩa là đã kết nối API.
- Frontend chưa gọi backend.

Khi các bước trên chạy được, ta mới triển khai database schema và API nghiệp vụ. Không đưa secret vào Git; không commit `.env`.
