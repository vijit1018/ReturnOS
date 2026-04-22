import { apiRequest } from "../../api/client";
import type { Refund } from "../../api/types";

export async function fetchReturnRefunds(token: string, returnId: string) {
  return apiRequest<Refund[]>(`/returns/${returnId}/refunds`, { token });
}
