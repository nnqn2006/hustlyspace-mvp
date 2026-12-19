# Hustlyspace Review API + Matching Engine v1.0.9

This patch extends the local Hustlyspace backend after Competition Taxonomy Mapping v1.0.7 (Hotfix 01).

## Included

- Alembic migration `0005_taxonomy_audit` adds an append-only review-event table.
- Reviewer API: single review, atomic batch review, and review-history retrieval.
- All review actions require the existing development identity header `X-Dev-User-ID`.
- Matching Engine `matching_v1.0`: deterministic weighted relevance score, skill gap signals, explanations, and data-coverage reporting.
- 7 new tests. Combined suite: 52 tests passing in the build environment.
- PowerShell script to preview and optionally apply the reviewed taxonomy proposals for all seven competitions.

## Important semantics

A mapping marked `approved` is an internal relevance association only. `is_official_requirement` is never changed by the review API and remains false for competition seed mappings. Eligibility is not inferred from these links. Match score is not an acceptance or winning probability.

Matching weights:

- Skill alignment: 45%
- Interest alignment: 35%
- Preference fit: 20%

When a component cannot be calculated, its weight is excluded and the remaining available weights are normalized. `data_coverage_percent` reports how much of the original weighted model was available.

Only approved mappings are used. `pending_review` and `rejected` mappings are ignored.

## Apply to the user's existing project

1. Stop Uvicorn (Ctrl+C) but leave PostgreSQL running.
2. Extract this ZIP into the existing project root, preserving the `backend` and `scripts` folders.
3. In PowerShell, go to the backend folder and run:

```powershell
cd "D:\Hustlyspace_MVP_Repo_v1.0.1\Hustlyspace_MVP_Repo_v1.0.1\backend"
& .\.venv\Scripts\python.exe -m alembic current
& .\.venv\Scripts\python.exe -m alembic upgrade head
& .\.venv\Scripts\python.exe -m pytest -q
```

Expected Alembic head: `0005_taxonomy_audit`.

4. Restart the API:

```powershell
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

5. Open `http://127.0.0.1:8000/docs`.

## Review all 87 mapping proposals

First preview the exact pending IDs. From the project root:

```powershell
.\scripts\Review-All-Competition-TaxonomyMappings.ps1
```

The script is preview-only by default. It makes no database changes. Review the listed IDs and counts. To apply the supplied internal relevance decisions:

```powershell
.\scripts\Review-All-Competition-TaxonomyMappings.ps1 -Apply
```

This uses the local-only reviewer UUID `aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa`. In production, replace the development header with verified Supabase JWT authentication plus reviewer-role authorization. The script approves proposals as internal relevance associations only; it does not claim these are organizer requirements.

## Verify review status

```powershell
$base = "http://127.0.0.1:8000/api/v1"
$headers = @{ "X-Dev-User-ID" = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa" }
Invoke-RestMethod -Uri "$base/competitions/dbc/taxonomy-mappings?review_status=approved" -Headers $headers | ConvertTo-Json -Depth 8
```

Review history:

```powershell
Invoke-RestMethod -Uri "$base/competitions/dbc/taxonomy-mappings/1/history" -Headers $headers | ConvertTo-Json -Depth 8
```

## Verify Matching Engine

Use an existing demo student UUID:

```powershell
$base = "http://127.0.0.1:8000/api/v1"
$headers = @{ "X-Dev-User-ID" = "0f6e1d0d-3f2d-4f10-9a8b-7fd9f4f15a01" }
Invoke-RestMethod -Uri "$base/matching/recommendations" -Headers $headers | ConvertTo-Json -Depth 12
```

Check:

- `algorithm_version` is `matching_v1.0`.
- `match_score` is null and `score_status=insufficient_data` when no approved mapping/data exists.
- `data_coverage_percent` is shown separately from score.
- `eligibility_status` remains `needs_confirmation` until structured eligibility is implemented.
- `related_skill_gaps` are relevance signals, not official required skills.

## Local limitations / production readiness

- `X-Dev-User-ID` is a development-only shim, not production authentication.
- Reviewer access is not role-secured yet; production requires Supabase JWT and reviewer authorization.
- Matching v1 does not parse free-text eligibility rules.
- Matching v1 compares only available structured preference fields. Competition difficulty is used only when marked official.
- Recommendations are recalculated at request time; this version does not persist snapshots or user feedback.
- No LLM call is made in the scoring path. Deterministic rules keep the baseline reproducible.


## v1.1.0 Frontend Matching Integration and confidence correction

- The Home screen now fetches live personalized recommendations from `GET /api/v1/matching/recommendations`.
- Configure `frontend/.env.local` using `.env.example`, including `VITE_API_BASE_URL` and `VITE_DEV_USER_ID`.
- The UI separates scoring-component coverage from verified-skill-evidence coverage.
- Backend confidence is a heuristic quality label: high requires at least 80% scoring coverage and at least 70% matched-skill evidence coverage; medium indicates usable but not fully verified inputs; low indicates insufficient coverage.
- Confidence is not a statistical probability. The matching score is not a probability of admission or winning.
- Existing non-API competition cards, registration detail screens and preparation plan remain prototype/local-demo content; this patch does not represent full database synchronization or production authentication.

### Local setup
1. Copy `frontend/.env.example` to `frontend/.env.local`.
2. Confirm the API is running at `http://127.0.0.1:8000`.
3. Set `VITE_DEV_USER_ID` to the local demo profile UUID.
4. Run `npm install` once, then `npm run dev` from `frontend`.
5. Open `http://localhost:5173` and sign in to the prototype; Home displays live backend recommendations.
