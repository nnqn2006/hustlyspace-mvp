# Hustlyspace Student Profile & Skill Evidence Patch v1.0.6

This patch adds the first student-owned profile and skill evidence APIs on top of the current v1.0.5 codebase.

## Included

- SQLAlchemy models for `student_profiles`, `student_preferences`, `student_interests`, `student_skills`, `skill_evidence`.
- Alembic migration `0003_student_profile`, following `0002_skill_taxonomy`.
- REST endpoints for profile CRUD, preferences, interests, student skills, and skill evidence.
- A local-only `X-Dev-User-ID` identity dependency. It works only when `APP_ENV=development`.
- New automated tests and Vietnamese local testing guide.

## Important security notes

- This patch does NOT implement production authentication. `X-Dev-User-ID` is a development test shim only; it is rejected outside development mode.
- Before deployment, replace this dependency with Supabase JWT verification. Never trust a user UUID sent in a request body.
- `student_profiles.user_id` is a UUID intended to match the Supabase Auth user UUID. It is not linked to a local `users` password table.
- Evidence is always created with `pending_review`; a student cannot mark their own evidence verified.
- Profiles and evidence default to private.
- File uploads are not included. CV/avatar/cover/evidence are URL references only.

## Install

Extract the ZIP into the project root, preserving the existing `.env`, `.venv`, database volume, and seed data.

Then:

```powershell
cd .\backend
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
```

Expected revision: `0003_student_profile (head)`.

Do not rerun historical or skill taxonomy seed scripts for this patch.

See `docs/LOCAL_TESTING_STUDENT_PROFILE_VI.md` for PowerShell examples.
