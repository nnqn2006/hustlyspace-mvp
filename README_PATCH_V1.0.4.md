# Hustlyspace Competition Intelligence API Patch v1.0.4

## What this patch adds

- `GET /api/v1/competitions/{slug}/rubric`
- `GET /api/v1/competitions/{slug}/rounds`
- `GET /api/v1/competitions/{slug}/sources`
- Optional filters for edition, rubric stage, official numeric rubric rows, source type and authority.
- Sources are deduplicated by `source_id` and include the editions they support.
- Automated tests for these endpoints.

## Apply to your existing project

1. Make sure you are at the repository root (the directory that contains `backend`, `frontend`, `data`, and `docker-compose.yml`).
2. Extract this ZIP directly into that root and allow files to merge/overwrite. The only existing file replaced is `backend/app/api/v1/router.py`; other application files in this patch are new. The router change preserves health, competitions and historical routes while registering the new router.
3. Do not run Alembic migration; the patch uses the existing eight Competition Intelligence tables.
4. Do not rerun the seed loader; no data changes are required.
5. Run tests from `backend`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Expected result: `16 passed`.

## Start API and try the new endpoints

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open another PowerShell window:

```powershell
$base = "http://127.0.0.1:8000/api/v1"
Invoke-RestMethod "$base/competitions/dbc/rubric"
Invoke-RestMethod "$base/competitions/dbc/rounds"
Invoke-RestMethod "$base/competitions/dbc/sources"
```

Swagger UI: http://127.0.0.1:8000/docs

## Data handling

- Rubric criterion points and weights remain null when no official numeric value has been captured.
- Data remains grouped by competition edition; editions are not silently merged.
- Empty deliverables indicate the data was not captured, not that none exist.
- Sources report their existing database `authority` and linked editions. This is not an independent verification of every source claim.
- These are read-only endpoints and they do not call an AI API.
