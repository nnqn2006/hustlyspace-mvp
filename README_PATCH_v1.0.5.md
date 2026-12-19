# Hustlyspace Skill Taxonomy Patch v1.0.5

This patch adds the canonical Skill Taxonomy and reviewable Rubric-to-Skill Mapping layer on top of the project after patches v1.0.2, v1.0.3, and v1.0.4 have been applied.

## Included

- 5 new database tables via Alembic revision `0002_skill_taxonomy`
- 9 bilingual skill categories
- 53 canonical bilingual skills
- 38 aliases
- 5 proficiency reference levels
- 99 rubric-to-skill mapping proposals (all `pending_review`)
- Read APIs for taxonomy and competition skill mappings
- Idempotent seed script
- Tests and Vietnamese local setup guide

## Important safeguards

- Existing historical competition data is not replaced.
- The historical seed script is not run by this patch.
- No existing `.env`, `.venv`, Docker Compose, or frontend files are included.
- Mapping proposals are not official organizer requirements.
- Only `approved` mappings are eligible for matching.
- No target proficiency level is inferred from rubric points; `recommended_target_level` remains NULL.
- No mapping-review/write API is exposed until authentication and reviewer authorization are implemented.

## Apply

1. Extract the ZIP into the existing project root (the folder containing `backend`, `frontend`, `data`, and `docker-compose.yml`).
2. Follow `docs/SKILL_TAXONOMY_LOCAL_TEST_GUIDE_VI.md`.
3. Run tests before migrations.
4. Run `alembic upgrade head`.
5. Run `python -m scripts.seed_skills` from the backend folder.
6. Verify API results and database counts.

Tested in an isolated environment: 27 tests passed; PostgreSQL Alembic offline SQL generation succeeded. The user's local PostgreSQL migration and seed still need to be run and verified.
