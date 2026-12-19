import { getAccessToken } from "../lib/supabaseAuth";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1").replace(/\/$/, "");
const DEV_USER_ID = import.meta.env.VITE_DEV_USER_ID || "";

export async function fetchMatchingRecommendations({ limit = 50, signal } = {}) {
  const headers = { Accept: "application/json" };
  const token = await getAccessToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  else if (import.meta.env.DEV && DEV_USER_ID) headers["X-Dev-User-ID"] = DEV_USER_ID;
  else throw new Error("Please sign in to receive personalized recommendations.");

  const response = await fetch(`${API_BASE_URL}/matching/recommendations?limit=${limit}`, { method: "GET", headers, signal });
  if (!response.ok) {
    let detail = `API request failed (${response.status}).`;
    try { const body = await response.json(); if (body?.detail) detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail); } catch { /* Keep status */ }
    throw new Error(detail);
  }
  return response.json();
}
