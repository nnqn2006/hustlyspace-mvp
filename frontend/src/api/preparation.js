import { studentPortfolioApi } from "./studentPortfolio";

export const preparationApi = {
  listPlans: (competitionSlug) => studentPortfolioApi.request(`/preparation/plans${competitionSlug ? `?competition_slug=${encodeURIComponent(competitionSlug)}` : ""}`),
  generatePlan: (payload) => studentPortfolioApi.request("/preparation/plans/generate", { method: "POST", body: payload }),
  updateTask: (planId, taskId, completed) => studentPortfolioApi.request(
    `/preparation/plans/${planId}/tasks/${encodeURIComponent(taskId)}`,
    { method: "PATCH", body: { completed } },
  ),
};
