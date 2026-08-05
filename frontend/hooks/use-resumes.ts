import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { queryKeys } from "@/lib/query-keys";

export function useResumes() {
  return useQuery({
    queryKey: queryKeys.resumes,
    queryFn: () => api.resumes.list(),
  });
}

export function useResume(id: string) {
  return useQuery({
    queryKey: queryKeys.resume(id),
    queryFn: () => api.resumes.get(id),
    enabled: !!id,
  });
}

export function useUploadResume() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ file, title }: { file: File; title?: string }) =>
      api.resumes.upload(file, title),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.resumes }),
  });
}

export function useSetDefaultResume() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.resumes.setDefault(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.resumes }),
  });
}

export function useDeleteResume() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.resumes.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.resumes }),
  });
}
