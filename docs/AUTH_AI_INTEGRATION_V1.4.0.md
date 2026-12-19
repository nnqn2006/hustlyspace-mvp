# Hustlyspace Auth & AI Preparation Integration v1.4.0

## Included

- Supabase Auth password signup/login/logout using the Supabase Auth HTTP endpoints.
- Frontend session persistence and refresh-token handling.
- FastAPI Bearer JWT verification. ES256/RS256 tokens are verified locally against the Supabase JWKS endpoint; legacy HS256 tokens are validated by calling the Supabase Auth `/user` endpoint. Unsupported algorithms are rejected.
- `X-Dev-User-ID` remains available only while `APP_ENV=development`. It is not accepted when `APP_ENV=production`.
- One onboarding endpoint that persists the student's profile, goals, experience summary, interests, preferences and taxonomy-matched skills.
- AI preparation plan generation through the OpenAI Responses API with Structured Outputs (JSON Schema).
- PostgreSQL storage for each plan and its completed checklist task IDs.
- Per-user rate guard: maximum five AI plan generations per rolling 24-hour window.

## Environment

`backend/.env`:

```env
APP_ENV=development
CORS_ORIGINS=http://localhost:5173
DATABASE_URL=postgresql+psycopg://...
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
SUPABASE_PUBLISHABLE_KEY=YOUR_SUPABASE_PUBLISHABLE_KEY
OPENAI_API_KEY=YOUR_OPENAI_API_KEY
OPENAI_MODEL=gpt-6.2-sol
```

`frontend/.env.local`:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=YOUR_SUPABASE_PUBLISHABLE_KEY
```

The OpenAI key belongs only in `backend/.env` or the backend host's secret environment configuration. Never use a `VITE_` prefix for it. Do not commit either real `.env` file.

## Supabase Dashboard

In **Authentication → URL Configuration**, set the local Site URL to `http://localhost:5173` while developing. Add the exact local redirect URL and the future Vercel production URL to the allowed redirect URLs. Configure email confirmation according to the intended signup experience. When email confirmation is enabled, the UI informs the user to confirm their email and then log in.

## Apply locally

Run from the repository root in PowerShell:

```powershell
cd .\backend
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m alembic upgrade head
& .\.venv\Scripts\python.exe -m pytest -q
```

Then in a second PowerShell window:

```powershell
cd .\frontend
npm ci
npm run build
npm run dev
```

The new Alembic revision is `0007_preparation_plans`. Apply it to the PostgreSQL database you intend to use. Do not run `docker compose down -v`.

## API routes added

- `POST /api/v1/profile/onboarding`
- `GET /api/v1/preparation/plans`
- `GET /api/v1/preparation/plans/{plan_id}`
- `POST /api/v1/preparation/plans/generate`
- `PATCH /api/v1/preparation/plans/{plan_id}/tasks/{task_id}`

All of these routes require a valid Supabase Bearer access token, except that local development may use the existing explicit dev identity header.

## Data handling and limitations

- Supabase Auth owns account credentials and issues access tokens. Hustlyspace does not store a password.
- The Render/PostgreSQL application database stores profile and preparation data keyed by the Supabase Auth user UUID. It is a separate database, so it does not define a cross-database foreign key to `auth.users`.
- Skills that cannot be matched to the active taxonomy are returned as `unmatched_skills`; they are not silently inserted into the taxonomy or included in matching.
- The current demo competition detail screen supplies illustrative competition objects. AI plans are grounded in the supplied fields and clearly carry assumptions/limitations; the UI does not treat those objects' historical statistics or rubric entries as verified facts.
- The 5-generation limit is a basic per-user application guard, not a complete abuse-prevention or billing quota system. Set spending limits in the OpenAI API project as well.
- Frontend session tokens are held in browser local storage for this MVP implementation. A production hardening pass should review the complete XSS/CSP posture and consider an HttpOnly-cookie BFF design.
- The source build/test in this handoff does not prove the user's Supabase project settings, API billing, network access, or live OpenAI model entitlement. Those require an end-to-end run with the user's own configuration.
