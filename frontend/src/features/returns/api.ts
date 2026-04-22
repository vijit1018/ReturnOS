import { apiRequest } from "../../api/client";
import type { ReturnRequest } from "../../api/types";

export async function fetchReturns(token: string) {
  return apiRequest<ReturnRequest[]>("/returns", { token });
}

export async function fetchReturnDetail(token: string, returnId: string) {
  return apiRequest<ReturnRequest>(`/returns/${returnId}`, { token });
}
