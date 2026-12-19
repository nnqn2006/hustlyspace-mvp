# Hustlyspace Competition Taxonomy Mapping Patch v1.0.7

## Purpose

This patch adds an auditable crosswalk between:

1. `competitions.domains` -> `skill_categories` (`source_type=domain`, `target_type=skill_category`)
2. `competitions.skill_tags` -> canonical `skills` (`source_type=skill_tag`, `target_type=skill`)

It deliberately does **not** combine these two mapping types. The candidate records are editorial semantic proposals based on the competition-level metadata already stored in `competitions_seed.json`. They are not official organizer skill requirements and do not prove a skill is scored in a rubric.

## Seed pack summary

- Competitions covered: 7
- Domain-to-category proposals: 38
- Skill-tag-to-skill proposals: 49
- Total proposals: 87
- Unmapped source terms retained for manual review: 10
- All proposals: `pending_review`
- `is_official_requirement`: `false` for every proposal

The 10 unmapped terms are not silently discarded. For example, `e_commerce`, `product_design`, `engineering`, `ethics`, `design_thinking`, and `traction` do not have sufficiently direct equivalents in the current 53-skill taxonomy.

## Files to install

Copy the folder contents into the existing project root, preserving folder structure. The patch contains only new files plus two small integration files that are intentionally replacements:

- `backend/app/models/__init__.py`
- `backend/app/api/v1/router.py`

Keep your existing `.env`, `.venv`, database volume, and all existing data. Do not replace the whole repository and do not run `docker compose down -v`.

## Apply with PowerShell

Assuming the ZIP is downloaded to `D:\Downloads` and your project root is the folder containing `backend`, `frontend`, and `data`:

```powershell
# 1. Go to the project root
cd "D:\Hustlyspace_MVP_Repo_v1.0.1\Hustlyspace_MVP_Repo_v1.0.1"

# 2. Extract the patch to a temporary folder
$patchZip = "D:\Downloads\Hustlyspace_Competition_Taxonomy_Mapping_Patch_v1.0.7.zip"
$patchTemp = Join-Path $env:TEMP "hustlyspace_patch_107"
if (Test-Path $patchTemp) { Remove-Item $patchTemp -Recurse -Force }
Expand-Archive -Path $patchZip -DestinationPath $patchTemp -Force

# 3. Copy patch files over the project, preserving subfolders
Copy-Item -Path (Join-Path $patchTemp "*") -Destination . -Recurse -Force

# 4. Confirm new files exist
Test-Path .\backend\migrations\versions\0004_competition_taxonomy_mappings.py
Test-Path .\backend\scripts\seed_competition_taxonomy_mappings.py
Test-Path .\data\competition-taxonomy-mapping-v1\competition_taxonomy_mapping_proposals.json
```

Review copied files before proceeding; do not use `Remove-Item` on the project directory.

## Apply database migration

Open a PowerShell window for the backend:

```powershell
cd "D:\Hustlyspace_MVP_Repo_v1.0.1\Hustlyspace_MVP_Repo_v1.0.1\backend"
& .\.venv\Scripts\python.exe -m alembic upgrade head
```

Expected new revision: `0004_competition_taxonomy_mappings`.

## Validate the seed pack without inserting

```powershell
& .\.venv\Scripts\python.exe -m scripts.seed_competition_taxonomy_mappings --dry-run
```

Expected counts:

- `proposals_in_file: 87`
- `created: 87`
- `missing_competition: 0`
- `missing_target: 0`

If this is not the first run, `already_present` may be non-zero and `created` lower; the script is idempotent.

## Insert proposals

Only after the dry run matches expectations:

```powershell
& .\.venv\Scripts\python.exe -m scripts.seed_competition_taxonomy_mappings
```

Every row is inserted as `pending_review`. The script never automatically approves a mapping.

## Test

```powershell
& .\.venv\Scripts\python.exe -m pytest -q
```

The patch adds 7 tests. The expected suite total is 45 passed, assuming the existing v1.0.6 suite remains unchanged.

## New endpoint

`GET /api/v1/competitions/{slug}/taxonomy-mappings`

Optional filters:

- `source_type=domain|skill_tag`
- `review_status=pending_review|approved|rejected`

Example:

```text
GET http://127.0.0.1:8000/api/v1/competitions/dbc/taxonomy-mappings
GET http://127.0.0.1:8000/api/v1/competitions/dbc/taxonomy-mappings?source_type=skill_tag
GET http://127.0.0.1:8000/api/v1/competitions/dbc/taxonomy-mappings?review_status=approved
```

The output includes target labels, rationale, provenance, review status, whether it is currently eligible as a **relevance signal**, and a flag indicating that it is not an official requirement. Since all newly seeded mappings are pending, none is initially eligible for relevance matching.

## Review procedure

Use `data/competition-taxonomy-mapping-v1/mapping_review.csv` to review the 87 proposals. Use `unmapped_source_terms.csv` to review the 10 terms with no proposal.

For each candidate, verify:

1. Is the source term interpreted correctly in the context of this competition?
2. Is the target category/skill semantically defensible?
3. Is the relation `primary` or only `supporting`?
4. Is there an official edition-level source that supports this interpretation?
5. Is it a general relevance hint, or is it genuinely an official evaluated requirement? The latter must not be set without direct evidence from organizer material or rubric.

Do not approve a mapping solely because the source and target names look similar. Do not use `supporting` mappings at the same strength as `primary` mappings. A mapping approved from the seed metadata remains a relevance signal only; rubric-based scoring requires separately approved `rubric_skill_mappings`.

No approval-write API is included in this patch. That is intentional: reviewer identity, authorization and audit policy must be established before exposing review mutations over HTTP. Review state can be inspected through the new endpoint; write-side review workflow will be designed as a separate controlled step.
