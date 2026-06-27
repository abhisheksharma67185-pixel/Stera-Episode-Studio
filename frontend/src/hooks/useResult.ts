import { useQuery } from "@tanstack/react-query";

import { api } from "../api/client";

export function useResult(jobId: string | undefined) {
  return useQuery({
    queryKey: ["result", jobId],
    queryFn: () => api.getResult(jobId as string),
    enabled: Boolean(jobId),
    retry: false,
  });
}
