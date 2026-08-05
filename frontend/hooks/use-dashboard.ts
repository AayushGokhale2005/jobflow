import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { queryKeys } from "@/lib/query-keys";

export function useDashboardStats() {
  return useQuery({
    queryKey: queryKeys.dashboardStats,
    queryFn: () => api.dashboard.stats(),
  });
}

export function useRecentApplications(limit = 8) {
  return useQuery({
    queryKey: queryKeys.recentApplications,
    queryFn: () => api.dashboard.recentApplications(limit),
  });
}

export function useUpcomingInterviews() {
  return useQuery({
    queryKey: queryKeys.upcomingInterviews,
    queryFn: () => api.dashboard.upcomingInterviews(),
  });
}

export function useEmailActivity(limit = 10) {
  return useQuery({
    queryKey: queryKeys.emailActivity,
    queryFn: () => api.dashboard.emailActivity(limit),
  });
}
