import { useQuery } from "@tanstack/react-query";

import { fetchReturnDetail, fetchReturns } from "./api";

export function useReturns(token: string | null) {
  return useQuery({
    queryKey: ["returns"],
    queryFn: () => fetchReturns(token!),
    enabled: Boolean(token),
  });
}

export function useReturnDetail(token: string | null, returnId: string) {
  return useQuery({
    queryKey: ["returns", returnId],
    queryFn: () => fetchReturnDetail(token!, returnId),
    enabled: Boolean(token && returnId),
  });
}
