import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { queryKeys } from "@/lib/query-keys";
import type { UserSettingsUpdate } from "@/lib/types";

export function useSettings() {
  return useQuery({
    queryKey: queryKeys.settings,
    queryFn: () => api.settings.get(),
  });
}

export function useUpdateSettings() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: UserSettingsUpdate) => api.settings.update(payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.settings }),
  });
}
