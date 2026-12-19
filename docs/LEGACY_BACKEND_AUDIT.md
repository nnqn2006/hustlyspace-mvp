# Audit of teammate backend (`studentobject.py`)

Inspected source: `backend/legacy/teammate-backend/studentobject.py`, `teststudent.py`, `requirements.txt`.

## Reusable
- Eligibility validation is isolated in `validate_eligibility()`.
- Weighted matching baseline is in `evaluate_competition()` and returns an explainable breakdown.
- Historical ratio helpers handle `None` for undisclosed data.
- Skill-gap calculation and four-phase plan template provide an initial business-rule baseline.
- Password hashing uses PBKDF2 with per-user salt; tests cover several auth behaviors.
- Rule extraction captures evidence snippets and warns when fields are missing.

## Replace before production
- `INITIAL_COMPETITIONS` is explicitly synthetic/demo data.
- `competition_pool`, sessions, checklist and event logs use in-memory structures.
- User/profile persistence uses a JSON file (`hustly_users.json`).
- One 95 KB file owns schemas, domain logic, auth, API endpoints and HTML hosting.
- Authentication/session implementation is custom and process-local; sessions disappear at restart and do not work reliably across multiple workers/instances.
- `ChecklistToggleRequest` identifies tasks by `item_index`; use stable task UUIDs instead.
- `TEAMMATES` is hard-coded synthetic data.
- Rule extraction is regex/rule based, not LLM extraction.
- There is no OpenAI API integration, SQLAlchemy, Alembic or PostgreSQL driver in the supplied `requirements.txt`.
- The embedded `Hustly.html` UI is a separate older prototype; the current frontend is React/Vite.

## Test result

The supplied `teststudent.py` suite was run in this environment: **37 tests passed**. This only verifies the existing prototype behavior; it does not prove production readiness, database persistence, real competition data quality, or AI integration.

## Migration approach

Do not delete the legacy source yet. Extract pure business functions into new service modules, write tests against them, then remove the old runtime once equivalent endpoints and regression tests exist.
