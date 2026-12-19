# Hustlyspace MVP – v1.0.4

## Added
- `GET /api/v1/competitions/{slug}/rubric`
- `GET /api/v1/competitions/{slug}/rounds`
- `GET /api/v1/competitions/{slug}/sources`
- Edition filters on all three endpoints; rubric stage and official-numeric filters; source type and authority filters.
- Source deduplication with linked edition references.
- Seven automated tests covering grouped results, filters, sort order, source deduplication and 404 behavior.

## Compatibility and data safety
- Existing Historical Insight endpoints are unchanged.
- Uses existing Sprint 1 tables; no schema migration required.
- Read-only endpoints; no seed rerun or data mutation required.
- No OpenAI calls are made by these endpoints.
