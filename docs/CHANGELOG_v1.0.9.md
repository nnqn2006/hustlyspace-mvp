# Changelog — Hustlyspace Backend v1.0.9

## Competition Taxonomy Review API

- Added reviewer identity through the local development identity dependency.
- Added single mapping review and per-competition atomic batch review.
- Added append-only review audit events (reviewer UUID, before/after status, before/after relationship, note, timestamp).
- A mapping can transition from `pending_review` to `approved` or `rejected` once. Final decisions cannot be overwritten through the regular reviewer endpoint.
- Reviewed mappings use `mapping_method=human_validated`.
- The review API never changes `is_official_requirement`.

## Personalized Matching Engine v1.0

- Added `GET /api/v1/matching/recommendations`.
- Uses approved domain and skill-tag mappings only.
- Computes skill alignment, interest alignment and preference fit using weighted normalized scoring.
- Reports available data coverage, heuristic confidence, related skill gaps and explanations.
- Leaves eligibility at `needs_confirmation` because current organizer rules are not represented as structured, validated constraints.
- Includes all competitions in the response; insufficiently mapped competitions receive a null score rather than a fabricated zero.

## Verification

- 52 automated tests pass in the build environment.
- Review audit table DDL compiles with the PostgreSQL dialect.
- Alembic chain: `0004_taxonomy_map -> 0005_taxonomy_audit`.
