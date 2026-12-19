# Deployment plan (target architecture)

## Target services

| Part | Proposed provider | Responsibility |
|---|---|---|
| Frontend | Vercel | Build and serve the Vite static bundle; preview deployments from branches/PRs |
| Backend | Render Web Service | Run FastAPI with Uvicorn on `0.0.0.0:$PORT` |
| Database/Auth/Storage | Supabase | Managed PostgreSQL, Supabase Auth and private/public Storage buckets |
| AI | OpenAI API | Called by FastAPI only; key stored as a backend secret |

Provider choices are a proposal, not services already configured. The final selection must consider the team's budget, free-tier limits, data region, and account access.

## Environment separation

Maintain separate Development and Production values for:
- `VITE_API_BASE_URL`
- `VITE_SUPABASE_URL`
- `VITE_SUPABASE_PUBLISHABLE_KEY`
- `DATABASE_URL`
- `SUPABASE_URL` / backend token-verification settings
- `OPENAI_API_KEY` and `OPENAI_MODEL`
- `CORS_ORIGINS`

Never put database passwords, service-role/secret keys or OpenAI keys into `VITE_*` variables.

## Render backend settings (planned)

- Root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/api/v1/health`
- Add secrets through the provider dashboard, not Git.

## Vercel frontend settings (planned)

- Root directory: `frontend`
- Framework: Vite
- Build command: `npm run build`
- Output directory: `dist`
- Configure only the public Vite variables.

## Release checklist

- [ ] GitHub repository created and baseline pushed
- [ ] Supabase project created; Auth redirect URLs configured
- [ ] Database migrations applied to staging
- [ ] Seed data checked and imported with provenance
- [ ] RLS policies and API authorization tests pass
- [ ] OpenAI key stored only in backend secrets
- [ ] Production CORS permits only the deployed frontend origin
- [ ] Frontend and backend health smoke tests pass
- [ ] Logs do not expose passwords, tokens, CV contents or API keys
- [ ] Backup/restore and data deletion behavior reviewed

## Provider docs

- Render FastAPI deployment: https://render.com/docs/deploy-fastapi
- Vite deployment: https://vite.dev/guide/static-deploy
- Vercel Vite deployment: https://vercel.com/docs/frameworks/frontend/vite
- Supabase Auth: https://supabase.com/docs/guides/auth
- Supabase Postgres connection methods: https://supabase.com/docs/guides/database/connecting-to-postgres
- OpenAI Responses API: https://developers.openai.com/api/reference/responses/overview
- OpenAI file inputs: https://developers.openai.com/api/docs/guides/file-inputs
