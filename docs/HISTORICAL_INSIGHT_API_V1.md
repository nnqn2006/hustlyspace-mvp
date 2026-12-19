# Historical Insight API v1

## Endpoints

- `GET /api/v1/competitions/{slug}/historical`
  - Returns competition-level summary, edition-level metrics, rounds, rubric criteria, outcomes, linked sources, counts, and methodology limitations.
- `GET /api/v1/competitions/{slug}/editions/{edition_id}/historical`
  - Returns the same historical detail for one edition.

## Design rules

1. The API returns facts stored in PostgreSQL; it does not create missing statistics.
2. Editions remain separate. Aggregate editions are not treated as ordinary single-season editions.
3. Metrics retain their unit, stage, population definition, geography, quality label, derivation flag, formula, and source IDs.
4. Rubric weights remain null when the official source does not publish numeric weights.
5. Linked source records are returned with publisher, title, URL, publication date, authority, claims, and notes.
6. Methodology notes explicitly prohibit treating historical selection ratios as personal acceptance or winning probabilities.

## Example PowerShell calls

```powershell
$base = "http://127.0.0.1:8000/api/v1"
Invoke-RestMethod "$base/competitions/dbc/historical" |
  ConvertTo-Json -Depth 12

Invoke-RestMethod "$base/competitions/dbc/editions/DBC_2025/historical" |
  ConvertTo-Json -Depth 12
```

## Validation

Run from `backend/`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The tests use an isolated in-memory SQLite database and do not alter the local PostgreSQL volume.
