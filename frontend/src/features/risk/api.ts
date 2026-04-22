import { apiRequest } from "../../api/client";
import type { RiskAssessment } from "../../api/types";

export async function fetchRiskAssessment(token: string, returnId: string) {
  return apiRequest<RiskAssessment>(`/returns/${returnId}/risk`, { token });
}

export async function assessRisk(token: string, returnId: string) {
  return apiRequest<RiskAssessment>(`/returns/${returnId}/risk-assess`, {
    method: "POST",
    token,
  });
}
