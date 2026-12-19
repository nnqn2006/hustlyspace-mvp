# API contract draft – v1

All routes use `/api/v1`. Protected routes receive `Authorization: Bearer <Supabase access token>`. The API must derive the current user's ID from the verified token, never from a client-supplied `user_id`.

## Health
- `GET /health` – liveness and database connectivity.

## Auth (Supabase client SDK)
- Sign-up, sign-in, sign-out and refresh are handled by Supabase Auth from the browser SDK.
- `GET /auth/me` – backend-verified identity and profile bootstrap.

## Profile
- `GET /profile/me`
- `PUT /profile/me`
- `GET /profile/me/skills`
- `PUT /profile/me/skills`
- `POST /profile/me/evidence`
- `DELETE /profile/me/evidence/{evidence_id}`

## Competition intelligence
- `GET /competitions`
- `GET /competitions/{competition_id}`
- `GET /competitions/{competition_id}/editions`
- `GET /competitions/{competition_id}/historical-insights`
- `GET /editions/{edition_id}/rubric`
- `GET /editions/{edition_id}/rounds`

## Matching and readiness
- `POST /matching/recommendations`
- `POST /competitions/{competition_id}/readiness`
- `GET /matches/{match_id}`

## Preparation
- `POST /competitions/{competition_id}/preparation-plans`
- `GET /preparation-plans`
- `GET /preparation-plans/{plan_id}`
- `PATCH /preparation-tasks/{task_id}`

## Organizer/Admin ingestion (role-protected)
- `POST /admin/competition-documents`
- `POST /admin/competition-documents/{document_id}/extract`
- `POST /admin/competition-editions/{edition_id}/approve`

## Standard error envelope

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The supplied data is invalid.",
    "request_id": "...",
    "details": []
  }
}
```

This is a draft contract. Endpoints will be finalized alongside the database models and frontend integration, then documented by FastAPI OpenAPI.
