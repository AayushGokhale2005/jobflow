import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { queryKeys } from "@/lib/query-keys";
import type { JobFilters } from "@/lib/types";

export function useJobs(filters?: JobFilters) {
  return useQuery({
    queryKey: queryKeys.jobs(filters as Record<string, unknown>),
    queryFn: () => api.jobs.list(filters),
  });
}

export function useJob(id: string) {
  return useQuery({
    queryKey: queryKeys.job(id),
    queryFn: () => api.jobs.get(id),
    enabled: !!id,
  });
}

export function useJobMatch(id: string) {
  return useQuery({
    queryKey: queryKeys.jobMatch(id),
    queryFn: () => api.jobs.match(id),
    enabled: !!id,
  });
}

export function useDiscoverJobs() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.jobs.discover(),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["jobs"] });
    },
  });
}
