# Changelog v1.0.6

- Added student_profiles, student_preferences, student_interests, student_skills and skill_evidence.
- Added development-only X-Dev-User-ID identity dependency. It rejects use outside APP_ENV=development.
- Added student profile, preference, interest, skill and evidence REST endpoints.
- Evidence defaults to pending_review; students cannot set verified status.
- Added five-skill limit matching the current profile UI.
- Added Alembic revision 0003_student_profile after 0002_skill_taxonomy.
- No historical or skill taxonomy seed data is modified.
