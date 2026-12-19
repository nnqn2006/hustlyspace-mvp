# Hustlyspace – Database Layer v1 (Vietnamese guide)

## Phạm vi đợt này

Đợt đầu chỉ triển khai **Competition Intelligence**: cuộc thi, mùa thi, nguồn dữ liệu, historical metrics, rounds, rubric và outcomes. Chưa tạo `users`/`student_profiles` vì auth đã được định hướng dùng Supabase Auth; cần chốt identity integration trước để tránh xây hai hệ thống user song song.

## 1. ORM là gì?

- Model: class Python ánh xạ tới một bảng SQL.
- Column: thuộc tính ánh xạ tới cột.
- Primary Key: định danh duy nhất một record.
- Foreign Key: ràng buộc record con thuộc record cha.
- Relationship: giúp truy cập quan hệ giữa các object Python.
- Migration: phiên bản hóa thay đổi schema, tránh tạo bảng thủ công và mất lịch sử thay đổi.

## 2. Cấu trúc

- `app/models/base.py`: Base chung.
- `app/models/historical.py`: SQLAlchemy models cho Historical Intelligence.
- `migrations/env.py`: cấu hình Alembic, import metadata.
- `migrations/versions/0001_create_historical_intelligence.py`: migration tạo bảng.
- `scripts/seed_historical.py`: nạp JSON seed có kiểm soát.

## 3. Chạy trên Windows PowerShell

Từ thư mục `backend`:

```powershell
# Kiểm tra các model có import được không
.\.venv\Scripts\python.exe -c "from app.models import Base; print(sorted(Base.metadata.tables.keys()))"

# Xem Alembic nhận migration
.\.venv\Scripts\python.exe -m alembic history

# Tạo bảng theo migration
.\.venv\Scripts\python.exe -m alembic upgrade head

# Xem revision hiện tại
.\.venv\Scripts\python.exe -m alembic current

# Nạp dữ liệu Historical Insights (chỉ chạy lần đầu trên DB trống)
.\.venv\Scripts\python.exe -m scripts.seed_historical
```

Nếu cần chạy lại seed để thay dữ liệu seed đã import bằng phiên bản trong repository:

```powershell
.\.venv\Scripts\python.exe -m scripts.seed_historical --replace
```

`--replace` xóa các competition IDs nằm trong seed pack và nguồn tương ứng trước khi nạp lại. Chỉ dùng trên môi trường local/dev, không dùng sau khi có dữ liệu organizer/user đã được tạo thủ công.

## 4. Kiểm tra dữ liệu

```powershell
docker exec hustlyspace-postgres psql -U hustlyspace -d hustlyspace -c "SELECT COUNT(*) AS competitions FROM competitions;"
docker exec hustlyspace-postgres psql -U hustlyspace -d hustlyspace -c "SELECT COUNT(*) AS editions FROM competition_editions;"
docker exec hustlyspace-postgres psql -U hustlyspace -d hustlyspace -c "SELECT c.name, e.season_label, COUNT(m.metric_id) AS metric_count FROM competitions c JOIN competition_editions e ON e.competition_id=c.competition_id LEFT JOIN competition_metrics m ON m.edition_id=e.edition_id GROUP BY c.name,e.season_label ORDER BY c.name,e.season_label;"
```

## 5. API kiểm chứng

Sau khi seed:

- `GET /api/v1/competitions`
- `GET /api/v1/competitions/dbc/editions`

Swagger: `http://127.0.0.1:8000/docs`.

## Lưu ý chất lượng dữ liệu

- Difficulty level là phân loại nội bộ của Hustlyspace, không phải rating chính thức của organizer.
- `edition_metadata` lưu điều kiện theo từng mùa, không áp điều kiện mùa hiện tại cho mọi mùa cũ.
- `source_ids`, `population_definition`, `unit`, `quality_label` phải được giữ để giải thích và truy xuất nguồn.
- Không tự tạo tỷ lệ chuyển vòng từ các mẫu số khác loại (ví dụ projects -> finalist teams).
