# Hướng dẫn Sprint Skill Taxonomy v1.0.5 (PowerShell)

## 1. Giải nén patch

Giải nén file patch vào project root hiện tại, không giải nén thành project mới. Không ghi đè `.env`, `.venv` hoặc `docker-compose.yml`.

## 2. Chạy test trước khi thay đổi database

```powershell
cd D:\Hustlyspace_MVP_Repo_v1.0.1\Hustlyspace_MVP_Repo_v1.0.1\backend
.\.venv\Scripts\python.exe -m pytest -q
```

Kết quả kỳ vọng: `27 passed`.

## 3. Kiểm tra Alembic revision

```powershell
.\.venv\Scripts\python.exe -m alembic history
.\.venv\Scripts\python.exe -m alembic current
```

Trước migration, current phải là `0001_historical (head)`.

## 4. Chạy migration mới

Đảm bảo Docker Desktop và container PostgreSQL đang chạy:

```powershell
$dockerExe = "$env:ProgramFiles\Docker\Docker\resources\bin\docker.exe"
& $dockerExe compose ps
```

Sau đó:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
```

Kết quả kỳ vọng: `0002_skill_taxonomy (head)`.

Migration tạo 5 bảng mới:

- `skill_categories`
- `skills`
- `skill_aliases`
- `skill_proficiency_levels`
- `rubric_skill_mappings`

## 5. Kiểm tra bảng

```powershell
& $dockerExe exec hustlyspace-postgres psql -U hustlyspace -d hustlyspace -c "\dt"
```

Tổng số bảng dự kiến tăng từ 9 lên 14 (gồm `alembic_version`).

## 6. Nạp taxonomy và mapping proposals

```powershell
.\.venv\Scripts\python.exe -m scripts.seed_skills
```

Seed kỳ vọng tạo:

- 9 categories
- 53 skills
- 38 aliases
- 5 proficiency levels
- 99 rubric-skill mapping proposals (tất cả `pending_review`)

Chạy lại seed sẽ không tạo bản ghi trùng và không ghi đè trạng thái review hiện có.

## 7. Kiểm tra số lượng bằng SQL

Tại project root hoặc backend, dùng Docker CLI theo đường dẫn đầy đủ:

```powershell
& $dockerExe exec hustlyspace-postgres psql -U hustlyspace -d hustlyspace -c "SELECT 'skill_categories' AS table_name, COUNT(*) AS total FROM skill_categories UNION ALL SELECT 'skills', COUNT(*) FROM skills UNION ALL SELECT 'skill_aliases', COUNT(*) FROM skill_aliases UNION ALL SELECT 'skill_proficiency_levels', COUNT(*) FROM skill_proficiency_levels UNION ALL SELECT 'rubric_skill_mappings', COUNT(*) FROM rubric_skill_mappings ORDER BY table_name;"
```

## 8. Kiểm tra API

Khởi động FastAPI trong PowerShell riêng:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Ở cửa sổ khác:

```powershell
$base = "http://127.0.0.1:8000/api/v1"
Invoke-RestMethod "$base/skills/categories" | Format-Table category_id, name_en, name_vi, skill_count -AutoSize
Invoke-RestMethod "$base/skills?category_id=finance_investment" | ConvertTo-Json -Depth 6
Invoke-RestMethod "$base/skills/proficiency-scale" | Format-Table level, name_en, name_vi -AutoSize
Invoke-RestMethod "$base/competitions/cfa_research_challenge/skill-mappings" | ConvertTo-Json -Depth 10
Invoke-RestMethod "$base/competitions/cfa_research_challenge/skill-mappings?verification_status=approved" | ConvertTo-Json -Depth 6
```

**Expected safety behavior:** `approved_mapping_count` should be 0 and all initial proposals should say `pending_review`. This is intentional. Do not use pending proposals in matching.

## 9. Lưu ý

- Không chạy `docker compose down -v`.
- Không chạy lại `seed_historical.py`.
- Không tự chuyển `pending_review` thành `approved`.
- `recommended_target_level` đang để NULL có chủ đích.
