import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { queryKeys } from "@/lib/query-keys";

export function useSearch(q: string, types?: string[]) {
  return useQuery({
    queryKey: queryKeys.search(q, types),
    queryFn: () => api.search.query(q, types),
    enabled: q.trim().length >= 2,
  });
}
