# Competition Intelligence API v1.0.4

The read-only Competition Intelligence API extends the existing Historical Insight API and uses the eight Sprint 1 PostgreSQL tables. No migration or reseeding is required.

## Endpoints

### `GET /api/v1/competitions/{slug}/rubric`

Optional query parameters:
- `edition_id`: limit results to one edition; an edition not belonging to the competition returns 404.
- `stage`: exact, case-insensitive stage filter (for example `semifinal` or `final`).
- `official_only`: when `true`, include only criteria where the stored `official_numeric` flag is true.

Criteria are grouped by edition. The response includes total, official-numeric and qualitative criterion counts. Missing points and weights remain `null`; the API never infers official weights.

### `GET /api/v1/competitions/{slug}/rounds`

Optional query parameter: `edition_id`.

Rounds are grouped by edition and sorted by `round_order`. An empty `deliverables` list means no deliverables were captured in the current dataset, not that the round necessarily has no deliverables.

### `GET /api/v1/competitions/{slug}/sources`

Optional query parameters:
- `edition_id`
- `source_type`
- `authority`

Sources are deduplicated by `source_id`. Each source contains `linked_editions`, showing the editions connected through `edition_source_links`. `authority` describes the publisher/source category; it is not independent proof that every claim is verified.

## Response conventions

- Edition-specific data stays grouped by edition; values from separate seasons are not merged.
- Source URLs, publisher, claims, date and source type are passed through from the existing database records.
- The API is read-only and does not call an LLM.
- No database migration or seed command is needed for this patch.

## Error behavior

- 404 `Competition not found` when the slug does not exist.
- 404 `Competition edition not found` when `edition_id` does not belong to the competition.

## Local test

Run from `backend`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Expected suite result for this patch: `16 passed`.
