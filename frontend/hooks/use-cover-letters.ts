import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { queryKeys } from "@/lib/query-keys";
import type { CoverLetterGenerateRequest } from "@/lib/types";

export function useCoverLetters(params?: { page?: number; page_size?: number }) {
  return useQuery({
    queryKey: queryKeys.coverLetters(params),
    queryFn: () => api.coverLetters.list(params),
  });
}

export function useCoverLetter(id: string) {
  return useQuery({
    queryKey: queryKeys.coverLetter(id),
    queryFn: () => api.coverLetters.get(id),
    enabled: !!id,
  });
}

export function useGenerateCoverLetter() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: CoverLetterGenerateRequest) =>
      api.coverLetters.generate(payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["cover-letters"] }),
  });
}

export function useUpdateCoverLetter() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, markdown }: { id: string; markdown: string }) =>
      api.coverLetters.update(id, { markdown_content: markdown }),
    onSuccess: (_data, vars) => {
      qc.invalidateQueries({ queryKey: queryKeys.coverLetter(vars.id) });
      qc.invalidateQueries({ queryKey: ["cover-letters"] });
    },
  });
}

export function useDeleteCoverLetter() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.coverLetters.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["cover-letters"] }),
  });
}
