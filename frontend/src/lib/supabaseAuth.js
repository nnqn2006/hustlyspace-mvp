const SUPABASE_URL = (import.meta.env.VITE_SUPABASE_URL || "").replace(/\/$/, "");
const SUPABASE_PUBLISHABLE_KEY = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY || "";
const SESSION_KEY = "hustlyspace.auth.session";

export function isSupabaseConfigured() {
  return Boolean(SUPABASE_URL && SUPABASE_PUBLISHABLE_KEY);
}

function readSession() {
  try {
    const raw = window.localStorage.getItem(SESSION_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

function saveSession(payload) {
  if (!payload?.access_token || !payload?.refresh_token) return null;
  const session = {
    access_token: payload.access_token,
    refresh_token: payload.refresh_token,
    expires_at: payload.expires_at || Math.floor(Date.now() / 1000) + Number(payload.expires_in || 3600),
    token_type: payload.token_type || "bearer",
    user: payload.user || null,
  };
  window.localStorage.setItem(SESSION_KEY, JSON.stringify(session));
  return session;
}

function clearSession() {
  window.localStorage.removeItem(SESSION_KEY);
}

async function authRequest(path, { method = "GET", body, accessToken } = {}) {
  if (!isSupabaseConfigured()) {
    throw new Error("Supabase Auth is not configured. Check VITE_SUPABASE_URL and VITE_SUPABASE_PUBLISHABLE_KEY.");
  }
  const headers = {
    apikey: SUPABASE_PUBLISHABLE_KEY,
    Accept: "application/json",
  };
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  const response = await fetch(`${SUPABASE_URL}/auth/v1${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const payload = response.status === 204 ? null : await response.json().catch(() => null);
  if (!response.ok) {
    const message = payload?.msg || payload?.message || payload?.error_description || payload?.error || `Supabase Auth request failed (${response.status}).`;
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  return payload;
}

export async function signUpWithSupabase(email, password, displayName) {
  const payload = await authRequest("/signup", {
    method: "POST",
    body: { email: email.trim().toLowerCase(), password, data: { display_name: displayName.trim() } },
  });
  const session = payload?.access_token ? saveSession(payload) : null;
  return { user: payload?.user || payload, session, confirmationRequired: !session };
}

export async function signInWithSupabase(email, password) {
  const payload = await authRequest("/token?grant_type=password", {
    method: "POST",
    body: { email: email.trim().toLowerCase(), password },
  });
  const session = saveSession(payload);
  if (!session) throw new Error("Supabase did not return a valid session. Check your email confirmation settings.");
  return { user: payload.user, session };
}

export async function getAccessToken() {
  const session = readSession();
  if (!session?.access_token || !session?.refresh_token) return null;
  const expiresAt = Number(session.expires_at || 0);
  if (expiresAt > Math.floor(Date.now() / 1000) + 60) return session.access_token;

  try {
    const refreshed = await authRequest("/token?grant_type=refresh_token", {
      method: "POST",
      body: { refresh_token: session.refresh_token },
    });
    return saveSession(refreshed)?.access_token || null;
  } catch (error) {
    if ([400, 401, 403].includes(error.status)) {
      clearSession();
      throw new Error("Your session has expired. Please log in again.");
    }
    throw error;
  }
}

export async function getCurrentSupabaseUser() {
  const token = await getAccessToken();
  if (!token) return null;
  try {
    const user = await authRequest("/user", { accessToken: token });
    const session = readSession();
    if (session) {
      session.user = user;
      window.localStorage.setItem(SESSION_KEY, JSON.stringify(session));
    }
    return user;
  } catch (error) {
    if ([400, 401, 403].includes(error.status)) {
      clearSession();
      return null;
    }
    throw error;
  }
}

export async function signOutSupabase() {
  const token = await getAccessToken().catch(() => null);
  try {
    if (token) await authRequest("/logout", { method: "POST", accessToken: token });
  } finally {
    clearSession();
  }
}

export function clearSupabaseSession() {
  clearSession();
}
