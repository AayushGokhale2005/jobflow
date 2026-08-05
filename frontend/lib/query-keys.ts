export const queryKeys = {
  me: ["me"] as const,
  profile: ["profile"] as const,
  settings: ["settings"] as const,
  notifications: (params?: Record<string, unknown>) =>
    ["notifications", params] as const,
  dashboardStats: ["dashboard", "stats"] as const,
  analytics: (params?: Record<string, unknown>) =>
    ["analytics", params] as const,
  jobs: (filters?: Record<string, unknown>) => ["jobs", filters] as const,
  job: (id: string) => ["jobs", id] as const,
  jobMatch: (id: string) => ["jobs", id, "match"] as const,
  applications: (filters?: Record<string, unknown>) =>
    ["applications", filters] as const,
  application: (id: string) => ["applications", id] as const,
  resumes: ["resumes"] as const,
  resume: (id: string) => ["resumes", id] as const,
  coverLetters: (filters?: Record<string, unknown>) =>
    ["cover-letters", filters] as const,
  coverLetter: (id: string) => ["cover-letters", id] as const,
  emails: (filters?: Record<string, unknown>) => ["emails", filters] as const,
  email: (id: string) => ["emails", id] as const,
  search: (q: string, types?: string[]) => ["search", q, types] as const,
  recentApplications: ["dashboard", "recent-applications"] as const,
  upcomingInterviews: ["dashboard", "upcoming-interviews"] as const,
  emailActivity: ["dashboard", "email-activity"] as const,
};
