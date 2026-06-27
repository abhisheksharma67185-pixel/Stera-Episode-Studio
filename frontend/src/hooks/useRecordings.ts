import { useQuery } from "@tanstack/react-query";

import { api } from "../api/client";

export function useRecordings() {
  return useQuery({
    queryKey: ["recordings"],
    queryFn: api.getRecordings,
  });
}
