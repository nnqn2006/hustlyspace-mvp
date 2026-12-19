# Changelog v1.0.7

## Added
- `competition_taxonomy_mappings` table for competition metadata-to-taxonomy mapping proposals.
- Alembic migration `0004_competition_taxonomy_mappings`.
- 38 domain-to-category proposals and 49 skill-tag-to-skill proposals; all pending review.
- 10 explicitly retained unmapped source terms.
- Idempotent seed script with dry-run support.
- Read-only API endpoint `GET /api/v1/competitions/{slug}/taxonomy-mappings` with source/status filters.
- Methodology and review documentation plus CSV review files.
- Seven tests for mapping API and seed integrity.

## Safety/data policy
- No proposal is seeded as approved.
- No candidate is marked as an official organizer requirement.
- Review mutation endpoints are intentionally excluded until reviewer authorization and audit policy are designed.
