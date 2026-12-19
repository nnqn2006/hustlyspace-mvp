# Student Profile & Skill Evidence API v1.0.6

## Identity design

- `student_profiles.user_id` is a UUID intended to equal the Supabase Auth user UUID.
- This migration deliberately does not create a second password/account table.
- Local development uses `X-Dev-User-ID`; the dependency rejects requests outside `APP_ENV=development`.
- Before production, replace the development dependency with Supabase JWT verification (JWKS/signature, issuer, audience, expiry, subject), and never trust a user ID supplied in a request body.

## Tables

1. `student_profiles`: personal/academic/public-profile fields; private by default.
2. `student_preferences`: goals, availability, team preference and preferred competition types.
3. `student_interests`: normalized domain interest keys and priorities.
4. `student_skills`: at most five selected skills for the current MVP, each with a 1–5 self-assessed level.
5. `skill_evidence`: projects, certificates, competition results and other evidence attached to a skill.

A student cannot set `review_status=verified` or a verified proficiency level through these endpoints. Evidence is created as `pending_review`. Verification must be an admin/reviewer workflow in a later phase.

## Endpoints

- `GET /api/v1/profile`
- `POST /api/v1/profile`
- `PATCH /api/v1/profile`
- `GET|PUT /api/v1/profile/preferences`
- `GET|PUT /api/v1/profile/interests`
- `GET|POST /api/v1/profile/skills`
- `PATCH|DELETE /api/v1/profile/skills/{skill_id}`
- `GET|POST /api/v1/profile/evidence`
- `DELETE /api/v1/profile/evidence/{evidence_id}`

All endpoints require local-development header `X-Dev-User-ID: <UUID>` until Supabase JWT authentication is integrated.

## Privacy and scope

- Profiles and evidence default to private.
- CV/avatar/cover/evidence are URL references only; file upload and object storage integration are not included in this patch.
- Date of birth and gender are intentionally omitted from the first backend slice. They are not required for current matching and should only be collected if a documented eligibility requirement and consent flow justify them.
- Public profile read endpoints are not included; private student data must not be exposed before authorization and field-level visibility rules are implemented.
- The maximum five selected skills reflects the current Hustlyspace UI. Revisit this constraint if product design changes.

## Matching safeguards

- `self_assessed_level` is user input and is not equivalent to verified competency.
- Evidence can support a skill but does not automatically raise a skill level.
- Only an admin review workflow may later mark evidence `verified`.
- The matching engine should consume self-assessed and verified evidence as separate signals, not treat them as equal.
