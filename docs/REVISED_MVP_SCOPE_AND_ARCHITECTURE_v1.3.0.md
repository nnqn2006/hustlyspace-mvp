# Hustlyspace revised MVP release scope (2026-12-19)

## Demo journey
1. Public landing -> sign up / sign in.
2. Authenticated user identity (UUID from Supabase Auth JWT) -> onboarding wizard.
3. Student profile, skills, evidence, projects/experience, achievements, interests, preferences saved in application database under the authenticated user UUID.
4. Discovery catalog is database-backed. No fabricated demo organizer, scores or historical counts.
5. Matching engine calculates deterministic relevance scores from approved taxonomy mappings and structured profile data. Scores are not admission or winning probabilities.
6. Competition detail includes current-edition status, organizer link, official requirements/rubric, verified historical insights, sources, match explanation and related skill gaps.
7. User clicks Save & Analyze Readiness -> backend retrieves the authenticated user's profile, approved mapping/rubric/source context and invokes OpenAI Responses API.
8. AI returns structured plan sections, weekly milestones and checklists; backend validates output and persists plan/tasks under the authenticated user and competition edition.
9. Progress changes persist and are visible in Your Activities.
10. Registration opens the organizer's official registration destination; Hustlyspace does not claim that an external registration has completed.

## Identity and data model
- Use Supabase Auth for credentials and identity. Supabase owns auth.users; never store raw passwords in the Hustlyspace application tables.
- Verify Supabase JWT server-side (JWKS/claims validation). Derive user_id only from verified JWT `sub`. Do not accept X-Dev-User-ID in production.
- Render PostgreSQL stores app-owned `student_profiles`, `student_preferences`, `student_interests`, `student_skills`, `skill_evidence`, `student_experiences`, `student_achievements`, `preparation_plans`, and `preparation_tasks`, all user-scoped by the verified auth UUID.
- Apply ownership constraints in every query and mutation. For multi-tenant data, do not trust client-supplied user_id.

## AI contract
- Keep deterministic matching as source of truth. AI does not set or alter match scores, official eligibility, rubric weights, historical counts, or winning probabilities.
- AI generates preparation plans/checklists grounded only in persisted profile, verified experience/evidence, official competition rubric/rules, and citations/sources supplied by the backend.
- Missing rules or history must be described as unavailable; never fill gaps with invented organizer requirements or statistics.
- Use OpenAI Responses API from FastAPI only. OPENAI_API_KEY must exist only in backend secret storage (local backend/.env and Render secrets), never in VITE_* variables or Git.
- Validate generated structured output using Pydantic, persist the raw model/version, prompt version, source ids and generated plan/tasks; expose user edit/regenerate controls.
- Have a deterministic fallback checklist marked `template_fallback`, never label it AI-generated if the LLM call fails.

## Competition catalog policy
- Keep the original seven core competitions.
- Add the six researched competitions from `competition_expansion_v1.3.0.json` as records with official source URLs and a snapshot date.
- Mark registration state accurately as of 2026-12-19 (open, closed, invitation-only, details pending).
- Use the historical status field to distinguish verified edition outcomes, global-series context, and not-disclosed history. Do not fabricate a historical trend where no prior metrics exist.
- New domain/skill mappings remain pending_review until a curator approves them. A record may be discoverable before it is eligible for personalized scoring.

## Staging release gates
1. Git ignore and secret scan passes; private GitHub repository.
2. Supabase Auth signup/login works; verified JWT accepted by backend; dev header disabled in production.
3. Render PostgreSQL migrations and seed run on staging database.
4. Catalog returns all persisted core + expansion competition records.
5. Matching returns a score and explainability payload for a new registered user.
6. Competition detail loads edition, rules, rubric, historical data availability and source links.
7. AI plan generation works with a real provider key; saved plan/tasks survive refresh and user re-login.
8. CORS is restricted to the deployed Vercel domain; no secrets in frontend bundle or Git.

## 40-minute scope control
Target a single complete vertical slice first: signup -> onboarding -> matching -> one competition detail -> AI checklist persistence. Add the six catalogue records with verified facts and honest history-status labels. Do not promise production-grade role management, full historical series for competitions without published data, or AI-generated scores within the timebox.
