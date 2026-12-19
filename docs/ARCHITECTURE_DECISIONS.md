# Architecture decisions (initial)

## ADR-001: Keep the current React/Vite frontend

**Decision:** Reuse the supplied Hustlyspace v0.3.3 UI as the visual base.

**Reason:** It already reflects the agreed student journey and avoids rebuilding validated screens. It is not yet connected to the production backend and still contains demo data/localStorage.

## ADR-002: FastAPI modular monolith for the MVP

**Decision:** Use one FastAPI application with separated API routers, schemas, domain services, repositories and AI adapters.

**Reason:** A microservice architecture would add deployment/observability complexity without an MVP-scale need. Modules can be split later if justified.

## ADR-003: PostgreSQL as the system of record

**Decision:** PostgreSQL stores user-owned data, competition editions, source provenance, metrics, rubric, mappings, match results and preparation tasks.

**Reason:** Historical insights require relational integrity and traceability. JSON/local in-memory storage is not an acceptable production store.

## ADR-004: Supabase Auth + Postgres + Storage (preferred managed path)

**Decision:** Use Supabase Auth for sign-in/sign-up, Supabase-managed PostgreSQL for app data, and Storage for uploaded CVs/booklets/evidence. FastAPI remains the business API.

**Security boundary:** Browser receives only the Supabase publishable key. Service-role/secret keys and database credentials remain server-side. FastAPI verifies user tokens and derives user_id from verified claims/provider response. Enable and test RLS for user-owned tables.

## ADR-005: Hybrid AI, not LLM-as-database

**Decision:** Deterministic services calculate eligibility, ratios, Profile Alignment, Skill Gap and checklist state. OpenAI Responses API supports document extraction, semantic mapping suggestions and grounded task wording.

**Guardrails:** AI output is schema-validated, source-linked, marked pending review and never silently promoted to official data. The LLM cannot invent historical counts or official rubric weights.

## ADR-006: No probability-of-winning metric

**Decision:** Matching outputs a transparent profile-alignment score and rule-based eligibility. Do not display an admission/winning probability without a validated predictive dataset and calibration study.

## ADR-007: Keep the backend modular monolith for the MVP

Suggested modules: auth adapter, profiles, skills, competitions, historical intelligence, matching, readiness, preparation, document ingestion and AI provider. Do not split into microservices until traffic/team ownership justifies it.
