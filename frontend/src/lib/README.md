# Frontend integration boundary

The React prototype currently reads demo competitions and persists profile/checklists to browser localStorage. Keep that behavior until the matching FastAPI endpoints and database migrations are implemented and tested.

Next integration steps:
1. Add a single Supabase browser client for sign-up/sign-in/session refresh.
2. Add one API client that sends the Supabase access token as `Authorization: Bearer ...`.
3. Replace demo competitions/profile/checklists with API responses screen by screen.
4. Remove localStorage as the source of truth after backend persistence is verified. A small local cache can remain for UX only.

Do not put the OpenAI API key or Supabase service-role key in Vite environment variables.
