const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1").replace(/\/$/, "");
const DEV_USER_ID = import.meta.env.VITE_DEV_USER_ID || "";

async function request(path, { method = "GET", body, signal } = {}) {
  if (!DEV_USER_ID) throw new Error("Set VITE_DEV_USER_ID in frontend/.env.local before opening Student Portfolio.");
  const headers = { Accept: "application/json", "X-Dev-User-ID": DEV_USER_ID };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
    signal,
  });
  if (!response.ok) {
    let message = `API request failed (${response.status}).`;
    try {
      const payload = await response.json();
      if (payload?.detail) message = typeof payload.detail === "string" ? payload.detail : JSON.stringify(payload.detail);
    } catch { /* retain status message */ }
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  if (response.status === 204) return null;
  return response.json();
}

export const studentPortfolioApi = {
  request,
  getProfile: () => request("/profile"),
  createProfile: (payload) => request("/profile", { method: "POST", body: payload }),
  updateProfile: (payload) => request("/profile", { method: "PATCH", body: payload }),
  getPreferences: () => request("/profile/preferences"),
  savePreferences: (payload) => request("/profile/preferences", { method: "PUT", body: payload }),
  getInterests: () => request("/profile/interests"),
  saveInterests: (items) => request("/profile/interests", { method: "PUT", body: { items } }),
  getSkills: () => request("/profile/skills"),
  getSkillCatalog: () => request("/skills?limit=100"),
  getSkillCategories: () => request("/skills/categories"),
  addSkill: (payload) => request("/profile/skills", { method: "POST", body: payload }),
  updateSkill: (skillId, payload) => request(`/profile/skills/${encodeURIComponent(skillId)}`, { method: "PATCH", body: payload }),
  deleteSkill: (skillId) => request(`/profile/skills/${encodeURIComponent(skillId)}`, { method: "DELETE" }),
  addEvidence: (payload) => request("/profile/evidence", { method: "POST", body: payload }),
  deleteEvidence: (evidenceId) => request(`/profile/evidence/${evidenceId}`, { method: "DELETE" }),
  getExperiences: () => request("/profile/experiences"),
  addExperience: (payload) => request("/profile/experiences", { method: "POST", body: payload }),
  updateExperience: (id, payload) => request(`/profile/experiences/${id}`, { method: "PATCH", body: payload }),
  deleteExperience: (id) => request(`/profile/experiences/${id}`, { method: "DELETE" }),
  getAchievements: () => request("/profile/achievements"),
  addAchievement: (payload) => request("/profile/achievements", { method: "POST", body: payload }),
  updateAchievement: (id, payload) => request(`/profile/achievements/${id}`, { method: "PATCH", body: payload }),
  deleteAchievement: (id) => request(`/profile/achievements/${id}`, { method: "DELETE" }),
};
