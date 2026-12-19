# Hustlyspace Auth + AI v1.4.0 handoff

This patch integrates Supabase password authentication, Supabase JWT validation in FastAPI, server-persisted student onboarding, and AI-generated preparation plans with a PostgreSQL checklist.

## Before applying

1. Keep the new OpenAI secret only in `backend/.env`. Do not paste it into chat, source files, or Git.
2. Put the Supabase project URL and publishable key in `frontend/.env.local`; the same project URL is required in `backend/.env`.
3. For best performance, use an asymmetric Supabase JWT signing key (ES256 or RS256); legacy HS256 is also supported by asking Supabase Auth to validate each request. Make sure **Authentication → URL Configuration** allows `http://localhost:5173`.

## Apply the patch

Extract `Hustlyspace_Auth_AI_v1.4.0_Patch.zip` into the project root and allow the listed source files to overwrite. The archive intentionally contains no real `.env` files, `node_modules`, `.venv`, or local database files.

## Verify on Windows PowerShell

```powershell
cd .\backend
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m alembic upgrade head
& .\.venv\Scripts\python.exe -m pytest -q
```

In a second PowerShell window, from the project root:

```powershell
cd .\frontend
npm ci
npm run build
npm run dev
```

Run the API from `backend` with the existing Uvicorn command and open `http://localhost:5173`. Test signup, email confirmation (when enabled), login, onboarding save, AI plan creation and checklist persistence.

## Added API routes

- `POST /api/v1/profile/onboarding`
- `GET /api/v1/preparation/plans`
- `GET /api/v1/preparation/plans/{plan_id}`
- `POST /api/v1/preparation/plans/generate`
- `PATCH /api/v1/preparation/plans/{plan_id}/tasks/{task_id}`

## Important scope and security notes

- Run Alembic revision `0007_preparation_plans` against PostgreSQL before generating AI plans. Do not use `docker compose down -v`.
- The development identity header is accepted only when `APP_ENV=development`; production requires a Supabase Bearer token. ES256/RS256 tokens are validated locally via JWKS, while HS256 tokens require `SUPABASE_PUBLISHABLE_KEY` and an Auth `/user` verification request.
- The application stores profile and plan rows keyed by the Supabase user UUID in the separate Render/PostgreSQL database. It does not store user passwords.
- Onboarding updates selected skills without deleting existing skill evidence. All new self-reported skills remain self-assessed.
- AI preparation is based on the fields sent by the current demo competition screens. It must not be treated as verification of official deadlines, eligibility, scoring rubrics, or historical results.
- Frontend access and refresh tokens are currently stored in localStorage for the MVP. Before production with real users, review XSS/CSP protections and consider an HttpOnly-cookie backend-for-frontend session design.
- The API model defaults to `gpt-6.2-sol` and can be changed via `OPENAI_MODEL` if another model is enabled for your API project.
