# Sprint 1 – Database implementation

## Decision
First domain migrated: Competition Intelligence. User/auth tables are deliberately deferred until Supabase Auth identity mapping is implemented.

## Tables
- competitions
- competition_editions
- data_sources
- edition_source_links
- competition_metrics
- competition_rounds
- rubric_criteria
- competition_outcomes

## Execution order
1. Import ORM models.
2. Check Alembic sees revision.
3. Upgrade PostgreSQL schema.
4. Seed the reviewed seven-competition dataset.
5. Verify database counts and source-linked metrics.
6. Verify list and edition APIs.

## Acceptance criteria
- `alembic current` reports `0001_historical`.
- Seed import completes without duplicate editions.
- Seven competitions are present.
- Each metric retains `unit`, `population_definition`, `quality_label`, `source_ids` and `is_derived`.
- `GET /api/v1/competitions` returns database-backed records.
- `GET /api/v1/competitions/{slug}/editions` returns season records.
