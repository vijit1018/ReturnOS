import { apiRequest } from "../../api/client";
import type { TokenResponse } from "../../api/types";

export type RegisterPayload = {
  email: string;
  password: string;
  role: "admin" | "reviewer";
};

export async function registerUser(payload: RegisterPayload) {
  return apiRequest("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function loginUser(payload: { email: string; password: string }) {
  return apiRequest<TokenResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
