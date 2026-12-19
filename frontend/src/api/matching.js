const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1").replace(/\/$/, "");
const DEV_USER_ID = import.meta.env.VITE_DEV_USER_ID || "";

export async function fetchMatchingRecommendations({ limit = 50, signal } = {}) {
  if (!DEV_USER_ID) {
    throw new Error("Set VITE_DEV_USER_ID in frontend/.env.local to connect the local demo student.");
  }

  const response = await fetch(`${API_BASE_URL}/matching/recommendations?limit=${limit}`, {
    method: "GET",
    headers: { "X-Dev-User-ID": DEV_USER_ID, Accept: "application/json" },
    signal,
  });

  if (!response.ok) {
    let detail = `API request failed (${response.status}).`;
    try {
      const body = await response.json();
      if (body?.detail) detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      // Keep the HTTP status message when the server did not return JSON.
    }
    throw new Error(detail);
  }
  return response.json();
}
