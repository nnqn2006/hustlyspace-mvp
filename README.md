# Hustlyspace MVP – Monorepo baseline

This repository combines the current React/Vite prototype, a new FastAPI service scaffold, the teammate's original backend (preserved under `backend/legacy/`), and the Historical Insights research pack.

## Product scope

1. Competition Intelligence: editions, sourced historical metrics, rounds and evaluation rubrics.
2. Personalized Competition Matching: eligibility + explainable profile alignment.
3. Skill Gap & Preparation: rubric-to-skill mapping, plans and persistent task progress.
4. AI support: rulebook extraction and grounded explanations. LLM output must be validated and reviewed before it becomes canonical competition data.

## Stack proposal

- Frontend: React 18 + Vite (existing prototype retained).
- API: FastAPI + Pydantic v2.
- Database: PostgreSQL 16; Supabase is the preferred managed option for hosted Postgres, Auth and Storage.
- ORM/migrations: SQLAlchemy 2 + Alembic (to be added in Sprint 1).
- Authentication: Supabase Auth; the frontend obtains a user access token and sends it to FastAPI. FastAPI validates the token before accessing user-owned records.
- AI: OpenAI Responses API, called only from the backend.
- Hosting target: Vercel for Vite frontend, Render for persistent FastAPI API, Supabase for Postgres/Auth/Storage. Final choice will be confirmed during deployment preparation.

## Repository map

```text
frontend/                         React/Vite prototype (UI starting point)
backend/app/                      New modular FastAPI service
backend/legacy/teammate-backend/  Original teammate implementation (reference)
data/historical-insights-v1/      Historical research dataset and SQL schema
supabase/migrations/              Version-controlled database migrations
scripts/                           Windows PowerShell helpers
 docs/                              Architecture, roadmap and API contracts
```

## Local setup (Windows PowerShell)

For the detailed step-by-step local run and test procedure in Vietnamese, see [`docs/LOCAL_TESTING_GUIDE_VI.md`](docs/LOCAL_TESTING_GUIDE_VI.md).

### 1. Start PostgreSQL

Install Docker Desktop, then from the repository root:

```powershell
docker compose up -d db
```

If you already have PostgreSQL installed, configure `DATABASE_URL` instead.

### 2. Backend

Use Python 3.12 for the project environment (recommended for dependency compatibility):

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API health: http://127.0.0.1:8000/api/v1/health
OpenAPI: http://127.0.0.1:8000/docs

The initial API scaffold intentionally exposes health only. Database models, migrations, auth, business endpoints and AI calls will be added in the next implementation steps; do not treat the scaffold as a finished backend.

### 3. Frontend

Open a second PowerShell window:

```powershell
cd frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Open the Vite URL (usually http://localhost:5173).

At this stage the UI still runs on its prototype data/localStorage. API client integration is the next phase, after the database and API contracts are fixed.

## Secrets

- Never commit `.env`, Supabase secret/service-role keys, database passwords or OpenAI API keys.
- Only the Supabase publishable key may be exposed to the browser.
- `OPENAI_API_KEY` is backend-only.
- The prototype's localStorage data is not the production persistence layer.

## Data quality rules

- Historical metrics must record population definition, unit, stage, geography scope and sources.
- Do not calculate a conversion rate if numerator and denominator count different populations (e.g. projects vs teams).
- Keep undisclosed values as `NULL`, not zero.
- Distinguish official rubric weights from Hustlyspace's own inferred difficulty/skill mappings.
- AI-extracted content starts as `pending_review`; it is not published automatically.

## Legacy backend

`backend/legacy/teammate-backend/studentobject.py` is preserved unchanged for traceability. It currently uses synthetic competition data and JSON/in-memory storage. It must not be deployed as the production API.
