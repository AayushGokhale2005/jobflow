import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { queryKeys } from "@/lib/query-keys";

export function useEmails(params?: {
  q?: string;
  category?: string;
  page?: number;
  page_size?: number;
}) {
  return useQuery({
    queryKey: queryKeys.emails(params),
    queryFn: () => api.emails.list(params),
  });
}

export function useEmail(id: string) {
  return useQuery({
    queryKey: queryKeys.email(id),
    queryFn: () => api.emails.get(id),
    enabled: !!id,
  });
}

export function useSyncEmails() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.emails.sync(),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["emails"] });
      qc.invalidateQueries({ queryKey: queryKeys.emailActivity });
    },
  });
}

export function useMarkEmailRead() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.emails.markRead(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["emails"] });
      qc.invalidateQueries({ queryKey: queryKeys.emailActivity });
    },
  });
}
