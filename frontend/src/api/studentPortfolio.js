import { getAccessToken } from "../lib/supabaseAuth";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1").replace(/\/$/, "");
const DEV_USER_ID = import.meta.env.VITE_DEV_USER_ID || "";

async function request(path, { method = "GET", body, signal } = {}) {
  const headers = { Accept: "application/json" };
  const token = await getAccessToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  else if (import.meta.env.DEV && DEV_USER_ID) headers["X-Dev-User-ID"] = DEV_USER_ID;
  else throw new Error("Please sign in to access your student profile.");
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
  completeOnboarding: (payload) => request("/profile/onboarding", { method: "POST", body: payload }),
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
  getSnapshot: async (email = "") => {
    const profile = await request("/profile");
    const [preferences, interests, skills, experiences] = await Promise.all([
      request("/profile/preferences").catch((error) => error.status === 404 ? null : Promise.reject(error)),
      request("/profile/interests"), request("/profile/skills"), request("/profile/experiences"),
    ]);
    const skillLevel = { 1: "Beginner", 2: "Basic", 3: "Intermediate", 4: "Advanced", 5: "Expert" };
    return {
      name: profile.display_name,
      email,
      university: profile.university || "",
      major: profile.major || "",
      year: profile.study_year ? `Year ${profile.study_year}` : "Year 1",
      location: profile.province || "",
      interests: interests.map((item) => item.domain_key.replaceAll("_", " ")),
      skills: skills.map((item) => ({ name: item.name_en, level: skillLevel[item.self_assessed_level] || "Beginner", evidence: item.verified_evidence_count ? "Verified" : "Self-assessed" })),
      experience: profile.experience_summary || (experiences.length ? `${experiences.length} portfolio experiences` : "No competition experience"),
      goals: profile.goals || [],
      hours: preferences ? `${preferences.available_hours_per_week} hours/week` : "4–6 hours/week",
      preferred: preferences?.preferred_team_size === 1 ? "Individual" : "Team-based",
      challenge: preferences?.challenge_preference || "intermediate",
      complete: true,
    };
  },
};
