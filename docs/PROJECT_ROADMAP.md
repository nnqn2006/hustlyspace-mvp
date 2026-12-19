# Hustlyspace MVP – delivery roadmap

## Sprint 0 – Repository and architecture baseline (current)
- [x] Inspect teammate backend and frontend prototype.
- [x] Preserve legacy backend unchanged.
- [x] Create a monorepo layout and environment templates.
- [x] Establish proposed stack and quality rules.
- [ ] Create new GitHub repository and push the baseline.

## Sprint 1 – Backend foundation + database
- Build SQLAlchemy 2 models and Alembic migrations.
- Create PostgreSQL tables for profiles, skills/evidence, competitions/editions, metrics/sources, rounds, rubric criteria, rubric-to-skill mappings, matches and preparation plans/tasks.
- Import the reviewed Historical Insights pack into a staging dataset, then publish approved rows.
- Add repository/service/API layers and CRUD endpoints.
- Add integration tests against PostgreSQL.

## Sprint 2 – Authentication and API contract
- Configure Supabase Auth.
- Verify access tokens in FastAPI; derive user_id from the verified token, never from request JSON.
- Add authorization tests to ensure one user cannot read or update another user's profile/plans.
- Publish OpenAPI contract and frontend TypeScript-friendly response shapes.

## Sprint 3 – Explainable matching and skill-gap engine
- Define Skill Taxonomy and proficiency scale.
- Map official rubric criteria to one or more skills with provenance and review status.
- Implement eligibility rules and versioned Profile Alignment score.
- Implement Skill Gap with current proficiency/evidence quality vs required proficiency.
- Keep win/acceptance probability out of the MVP.

## Sprint 4 – AI integration
- Integrate OpenAI Responses API only on the backend.
- Extract rulebook fields into strict Pydantic/JSON Schema outputs with page/evidence references.
- Validate data deterministically and save AI output as pending review.
- Add admin review/approve workflow.
- Generate grounded preparation task descriptions from approved rubric and skill-gap results.
- Add rate limits, file limits, timeouts, cost logging, caching and prompt/version tracking.

## Sprint 5 – Frontend integration
- Connect auth and profile wizard/editor.
- Replace Home discovery demo cards with API data.
- Connect competition details, historical insight and rubric.
- Connect matching/readiness, saved opportunities and preparation plans.
- Persist task progress in PostgreSQL and verify refresh/new-device behavior.
- Integrate existing Team Pool rather than creating a duplicate feature.

## Sprint 6 – QA and release hardening
- Unit, integration and end-to-end tests.
- CORS, secrets, file validation, authorization, logging and backups.
- Separate staging and production environment variables.
- Seed data review and source-quality report.

## Sprint 7 – GitHub CI/CD and deployment
- Push to new GitHub repository.
- Configure GitHub Actions for backend tests and frontend build.
- Deploy frontend (Vercel), backend (Render) and managed PostgreSQL/Auth/Storage (Supabase), subject to final account/region/cost checks.
- Configure production URLs, CORS, secrets, migrations and health checks.
- Run production smoke test.
