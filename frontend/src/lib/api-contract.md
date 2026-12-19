# Frontend API integration contract

Expected base URL: `VITE_API_BASE_URL` (default local: `http://localhost:8000/api/v1`).

For protected requests:
1. Read current Supabase session from the Supabase browser client.
2. Send `Authorization: Bearer ${session.access_token}`.
3. Do not send `user_id` to decide ownership.
4. Handle 401 by refreshing/ending the Supabase session; handle 403 as forbidden; handle 422 by rendering field validation.

The current App.jsx still uses local demo data. Do not partially mix remote competitions and local competition IDs until a stable UUID mapping is agreed.
