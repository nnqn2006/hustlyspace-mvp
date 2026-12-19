# Changelog – v1.0.5

## Added

- Canonical bilingual Skill Taxonomy: 9 categories and 53 skills.
- Five-level proficiency reference scale.
- Skill aliases for searchable synonyms.
- Rubric-to-skill mapping table with review state, mapping method, rationale, and optional target level.
- Read APIs for categories, skills, skill detail, proficiency scale, and competition-specific skill mappings.
- Idempotent taxonomy and mapping proposal seed script.
- Migration `0002_skill_taxonomy` following `0001_historical`.

## Safety and data-quality rules

- All initial rubric-to-skill relationships are `pending_review`.
- No mapping is eligible for matching until explicitly approved.
- Target proficiency level remains `NULL`; rubric points are not converted to proficiency levels.
- No official organizer requirement is inferred from a proposed skill mapping.

## Tests

- 27 backend tests passed in the isolated build environment.
- Seed was exercised against SQLite with the historical seed pack.
- A second seed run produced no duplicate rows.
- Alembic PostgreSQL offline SQL generation completed for revisions 0001 and 0002.

This is isolated test evidence. The migration and seed still need to be run and verified against the user's local PostgreSQL database.
