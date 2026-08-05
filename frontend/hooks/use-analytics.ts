import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { queryKeys } from "@/lib/query-keys";

export function useAnalyticsOverview(params?: { from?: string; to?: string }) {
  return useQuery({
    queryKey: queryKeys.analytics(params),
    queryFn: () => api.analytics.overview(params),
  });
}
