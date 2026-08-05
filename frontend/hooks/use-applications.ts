import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { queryKeys } from "@/lib/query-keys";
import type {
  Application,
  ApplicationCreate,
  ApplicationUpdate,
  PaginatedResponse,
} from "@/lib/types";

export function useApplications(params?: {
  status?: string;
  q?: string;
  page?: number;
  page_size?: number;
  sort?: string;
}) {
  return useQuery({
    queryKey: queryKeys.applications(params),
    queryFn: () => api.applications.list(params),
  });
}

export function useApplication(id: string) {
  return useQuery({
    queryKey: queryKeys.application(id),
    queryFn: () => api.applications.get(id),
    enabled: !!id,
  });
}

export function useCreateApplication() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: ApplicationCreate) => api.applications.create(payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["applications"] });
      qc.invalidateQueries({ queryKey: queryKeys.dashboardStats });
      qc.invalidateQueries({ queryKey: queryKeys.recentApplications });
    },
  });
}

export function useUpdateApplication() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: ApplicationUpdate }) =>
      api.applications.update(id, payload),
    onMutate: async ({ id, payload }) => {
      await qc.cancelQueries({ queryKey: ["applications"] });
      const previous = qc.getQueriesData<PaginatedResponse<Application>>({
        queryKey: ["applications"],
      });
      qc.setQueriesData<PaginatedResponse<Application>>(
        { queryKey: ["applications"] },
        (old) => {
          if (!old) return old;
          return {
            ...old,
            items: old.items.map((app) =>
              app.id === id ? { ...app, ...payload } : app
            ),
          };
        }
      );
      qc.setQueryData<Application[]>(queryKeys.recentApplications, (old) =>
        old?.map((app) => (app.id === id ? { ...app, ...payload } : app))
      );
      qc.setQueryData<Application[]>(queryKeys.upcomingInterviews, (old) =>
        old?.map((app) => (app.id === id ? { ...app, ...payload } : app))
      );
      return { previous };
    },
    onError: (_err, _vars, context) => {
      context?.previous?.forEach(([key, data]) => {
        qc.setQueryData(key, data);
      });
    },
    onSettled: () => {
      qc.invalidateQueries({ queryKey: ["applications"] });
      qc.invalidateQueries({ queryKey: queryKeys.dashboardStats });
      qc.invalidateQueries({ queryKey: queryKeys.recentApplications });
      qc.invalidateQueries({ queryKey: queryKeys.upcomingInterviews });
    },
  });
}

export function useDeleteApplication() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.applications.delete(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["applications"] });
      qc.invalidateQueries({ queryKey: queryKeys.dashboardStats });
      qc.invalidateQueries({ queryKey: queryKeys.recentApplications });
    },
  });
}
