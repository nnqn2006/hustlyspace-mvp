# Hướng dẫn kiểm thử Student Profile & Skill Evidence – v1.0.6

## 1. Cập nhật patch

Giải nén patch vào project root hiện tại. Không xóa `.env`, `.venv` hoặc Docker volume.

## 2. Chạy test

```powershell
cd .\backend
.\.venv\Scripts\python.exe -m pytest -q
```

Kết quả mong đợi: tất cả test PASS. Bản kiểm thử hợp nhất trong lúc tạo patch đạt 38 passed; số test của project local sẽ bằng số test baseline của bạn cộng 10 test mới.

## 3. Migration

```powershell
.\.venv\Scripts\python.exe -m alembic history
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
```

Revision mới: `0003_student_profile`.

## 4. Seed không chạy lại

Không chạy lại `seed_historical.py` hoặc `seed_skills.py`. Migration 0003 chỉ tạo các bảng user profile; các bảng dữ liệu cuộc thi và skill taxonomy hiện tại được giữ nguyên.

## 5. Chạy API

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Mở PowerShell thứ hai:

```powershell
$base = "http://127.0.0.1:8000/api/v1"
$headers = @{ "X-Dev-User-ID" = "0f6e1d0d-3f2d-4f10-9a8b-7fd9f4f15a01" }
```

## 6. Tạo profile

```powershell
$profile = @{
  display_name = "Demo Student"
  university = "University of Economics and Law"
  major = "Management Information Systems"
  study_year = 3
  graduation_year = 2028
  profile_visibility = "private"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "$base/profile" -Headers $headers -ContentType "application/json; charset=utf-8" -Body ([System.Text.Encoding]::UTF8.GetBytes($profile))
```

## 7. Thêm kỹ năng

```powershell
$skill = @{ skill_id = "market_research"; self_assessed_level = 3; is_highlighted = $true } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "$base/profile/skills" -Headers $headers -ContentType "application/json" -Body $skill
Invoke-RestMethod -Uri "$base/profile/skills" -Headers $headers | ConvertTo-Json -Depth 8
```

## 8. Thêm minh chứng

```powershell
$evidence = @{
  skill_id = "market_research"
  title = "Market research course project"
  evidence_type = "project"
  description = "A research project with survey and analysis."
  evidence_url = "https://example.com/project"
  visibility = "private"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "$base/profile/evidence" -Headers $headers -ContentType "application/json" -Body $evidence
```

Evidence is always `pending_review`; users cannot self-verify evidence.

## 9. Important

`X-Dev-User-ID` is a local testing shim only. Do not expose it as production authentication. Production deployment is blocked until Supabase JWT verification and authorization are implemented.
