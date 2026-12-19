# Hustlyspace Skill Taxonomy & Rubric Mapping v1.0

## Purpose

Create a canonical vocabulary of student skills that can be reused across competitions, student profiles, evidence, matching, skill-gap analysis, and preparation plans.

The taxonomy is a Hustlyspace product ontology. It is **not** a taxonomy issued by competition organizers and it does not claim that every listed skill is required by every competition.

## Included data

- 9 skill categories
- 53 canonical skills
- 38 search aliases
- 5 generic proficiency levels
- 99 rubric-to-skill mapping proposals across the current 44 captured rubric criteria

The 99 mapping rows are initial curated proposals for review. They are not official organizer requirements. All are seeded with `verification_status = 'pending_review'`, `mapping_method = 'curated_proposal'`, and `recommended_target_level = NULL`.

## Skill categories

1. Business & Strategy
2. Marketing & Growth
3. Finance & Investment
4. Research & Analytics
5. Product & Technology
6. Logistics & Operations
7. Entrepreneurship & Innovation
8. Communication & Leadership
9. Social Impact & Sustainability

## Proficiency scale

| Level | English | Vietnamese | Interpretation |
|---:|---|---|---|
| 1 | Beginner | Mới bắt đầu | Understands basic concepts; needs step-by-step guidance. |
| 2 | Basic | Cơ bản | Can perform simple tasks with examples or occasional support. |
| 3 | Working proficiency | Có thể thực hành độc lập | Can independently complete common tasks and provide relevant evidence. |
| 4 | Advanced | Nâng cao | Can handle complex tasks and justify trade-offs. |
| 5 | Expert | Chuyên sâu | Can lead, set standards, mentor, and demonstrate sustained outcomes. |

This is a shared reference scale, not a validated psychometric instrument. Student self-assessments must be distinguished from evidence-backed or externally verified capabilities. This patch does not yet store student skill assessments.

## Database tables

### `skill_categories`

Stores bilingual category names and descriptions, and display order.

### `skills`

Stores canonical bilingual skill definitions, category, skill type (`domain` or `transferable`), optional parent skill, and active status. The `skill_id` is a stable machine identifier such as `equity_valuation`.

### `skill_aliases`

Stores searchable synonyms and translations. An alias is unique per skill and language.

### `skill_proficiency_levels`

Stores the five shared reference levels.

### `rubric_skill_mappings`

Connects one competition rubric criterion to one canonical skill. A rubric criterion may map to multiple skills, and a skill may appear in many criteria.

Important fields:

- `relationship_type`: `primary` or `supporting`.
- `verification_status`: `pending_review`, `approved`, or `rejected`.
- `mapping_method`: `curated_proposal`, `ai_suggested`, or `human_validated`.
- `rationale`: why this relationship was proposed.
- `recommended_target_level`: nullable and intentionally unset in the initial seed.

Only mappings with `verification_status = 'approved'` are eligible for matching. The API exposes `is_eligible_for_matching` to make this explicit.

## Why no target level is seeded

A criterion's point allocation is not the same thing as a student's proficiency level. For example, a rubric may award 20 points for Valuation, but that does not prove that the organizer requires proficiency level 4. Hustlyspace must define and validate target levels separately, using explicit evidence or a documented internal methodology.

## Current mapping scope

Mappings are proposed by interpreting the captured rubric criterion and, where useful, the competition context. Each proposal explains its rationale. Ambiguous mappings (including the generic DBC criterion) remain pending review. These records must not be presented as official rubric requirements.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/skills/categories` | List bilingual skill categories and active skill counts. |
| GET | `/api/v1/skills` | Search/filter skills by category, type, or text. |
| GET | `/api/v1/skills/{skill_id}` | Get one skill and its aliases. |
| GET | `/api/v1/skills/proficiency-scale` | Get the shared five-level scale. |
| GET | `/api/v1/competitions/{slug}/skill-mappings` | Read edition-specific rubric-to-skill proposals and review states. |

`verification_status=approved` can be supplied to return approved mappings only. With no filter, the API returns all statuses.

## Seed behavior

Run from the `backend` directory:

```powershell
.\.venv\Scripts\python.exe -m scripts.seed_skills
```

The script is idempotent: it inserts missing categories, skills, aliases, levels, and mappings, and does not overwrite existing records or reviewer decisions. It never automatically approves a mapping.

To seed only the ontology and omit mapping proposals:

```powershell
.\.venv\Scripts\python.exe -m scripts.seed_skills --taxonomy-only
```

## Next work

1. Add secure admin review endpoints after authentication and roles are implemented.
2. Add student skill assessments and evidence records.
3. Define a validated target-level methodology; do not infer levels from rubric points.
4. Use only approved mappings in Matching and Skill Gap engines.
5. Evaluate proposed mappings with subject-matter reviewers from each domain.
