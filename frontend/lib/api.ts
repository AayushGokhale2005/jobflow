import axios, {
  AxiosError,
  AxiosInstance,
  AxiosRequestConfig,
  InternalAxiosRequestConfig,
} from "axios";
import type {
  AnalyticsOverview,
  Application,
  ApplicationCreate,
  ApplicationUpdate,
  CoverLetter,
  CoverLetterGenerateRequest,
  DashboardStats,
  EmailMessage,
  Job,
  JobFilters,
  JobMatch,
  LoginRequest,
  Notification,
  PaginatedResponse,
  Profile,
  ProfileUpdate,
  RegisterRequest,
  Resume,
  SearchResponse,
  TokenResponse,
  User,
  UserSettings,
  UserSettingsUpdate,
} from "./types";

// Same-origin by default so one Cloudflare Tunnel to the frontend can reach the API.
const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "/backend/api/v1";

const ACCESS_TOKEN_KEY = "access_token";
const REFRESH_TOKEN_KEY = "refresh_token";

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(ACCESS_TOKEN_KEY);
}

export function getRefreshToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(REFRESH_TOKEN_KEY);
}

export function setTokens(access: string, refresh: string) {
  localStorage.setItem(ACCESS_TOKEN_KEY, access);
  localStorage.setItem(REFRESH_TOKEN_KEY, refresh);
}

export function clearTokens() {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
}

function buildParams(params?: Record<string, unknown>) {
  if (!params) return undefined;
  const cleaned: Record<string, string | number | boolean> = {};
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined || value === null || value === "") continue;
    if (typeof value === "boolean" || typeof value === "number") {
      cleaned[key] = value;
    } else {
      cleaned[key] = String(value);
    }
  }
  return cleaned;
}

let refreshPromise: Promise<string | null> | null = null;

async function refreshAccessToken(client: AxiosInstance): Promise<string | null> {
  const refresh = getRefreshToken();
  if (!refresh) return null;
  try {
    const { data } = await client.post<TokenResponse>(
      "/auth/refresh",
      { refresh_token: refresh },
      { headers: { Authorization: undefined } }
    );
    setTokens(data.access_token, data.refresh_token);
    return data.access_token;
  } catch {
    clearTokens();
    return null;
  }
}

function createApiClient(): AxiosInstance {
  const client = axios.create({
    baseURL: API_BASE,
    headers: { "Content-Type": "application/json" },
    timeout: 30000,
  });

  client.interceptors.request.use((config: InternalAxiosRequestConfig) => {
    const token = getAccessToken();
    if (token && config.headers && !config.headers.Authorization) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  });

  client.interceptors.response.use(
    (response) => response,
    async (error: AxiosError) => {
      const original = error.config as AxiosRequestConfig & { _retry?: boolean };
      if (
        error.response?.status === 401 &&
        original &&
        !original._retry &&
        !original.url?.includes("/auth/refresh") &&
        !original.url?.includes("/auth/login")
      ) {
        original._retry = true;
        if (!refreshPromise) {
          refreshPromise = refreshAccessToken(client).finally(() => {
            refreshPromise = null;
          });
        }
        const newToken = await refreshPromise;
        if (newToken) {
          original.headers = {
            ...original.headers,
            Authorization: `Bearer ${newToken}`,
          };
          return client(original);
        }
        if (typeof window !== "undefined" && !window.location.pathname.startsWith("/login")) {
          window.location.href = `/login?next=${encodeURIComponent(window.location.pathname)}`;
        }
      }
      return Promise.reject(error);
    }
  );

  return client;
}

export const apiClient = createApiClient();

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail.map((d) => d.msg || JSON.stringify(d)).join(", ");
    }
    return error.message || "Request failed";
  }
  if (error instanceof Error) return error.message;
  return "Something went wrong";
}

/** Typed API surface */
export const api = {
  auth: {
    login: async (payload: LoginRequest) => {
      const { data } = await apiClient.post<TokenResponse>("/auth/login", payload);
      setTokens(data.access_token, data.refresh_token);
      return data;
    },
    register: async (payload: RegisterRequest) => {
      const { data } = await apiClient.post<TokenResponse>("/auth/register", payload);
      setTokens(data.access_token, data.refresh_token);
      return data;
    },
    me: async () => {
      const { data } = await apiClient.get<User>("/auth/me");
      return data;
    },
    logout: async () => {
      try {
        await apiClient.post("/auth/logout");
      } finally {
        clearTokens();
      }
    },
    providers: async () => {
      const { data } = await apiClient.get<{
        google: boolean;
        github: boolean;
        workos?: boolean;
      }>("/auth/providers");
      return data;
    },
    googleUrl: () => `${API_BASE}/auth/google`,
    githubUrl: () => `${API_BASE}/auth/github`,
  },

  profile: {
    get: async () => {
      const { data } = await apiClient.get<Profile>("/profile");
      return data;
    },
    update: async (payload: ProfileUpdate) => {
      const { data } = await apiClient.patch<Profile>("/profile", payload);
      return data;
    },
  },

  settings: {
    get: async () => {
      const { data } = await apiClient.get<UserSettings>("/settings");
      return data;
    },
    update: async (payload: UserSettingsUpdate) => {
      const { data } = await apiClient.patch<UserSettings>("/settings", payload);
      return data;
    },
  },

  notifications: {
    list: async (params?: { unread_only?: boolean; page?: number }) => {
      const { data } = await apiClient.get<PaginatedResponse<Notification>>(
        "/notifications",
        { params: buildParams(params) }
      );
      return data;
    },
    markRead: async (id: string) => {
      const { data } = await apiClient.patch<Notification>(`/notifications/${id}/read`);
      return data;
    },
    markAllRead: async () => {
      await apiClient.post("/notifications/read-all");
    },
  },

  dashboard: {
    stats: async () => {
      const { data } = await apiClient.get<DashboardStats>("/analytics/stats");
      return data;
    },
    recentApplications: async (limit = 8) => {
      const { data } = await apiClient.get<PaginatedResponse<Application>>(
        "/applications",
        { params: { page: 1, page_size: limit, sort: "-updated_at" } }
      );
      return data.items;
    },
    upcomingInterviews: async () => {
      const { data } = await apiClient.get<Application[]>("/applications/upcoming-interviews");
      return data;
    },
    emailActivity: async (limit = 10) => {
      const { data } = await apiClient.get<PaginatedResponse<EmailMessage>>("/emails", {
        params: { page: 1, page_size: limit, sort: "-received_at" },
      });
      return data.items;
    },
  },

  analytics: {
    overview: async (params?: { from?: string; to?: string }) => {
      const { data } = await apiClient.get<AnalyticsOverview>("/analytics/overview", {
        params: buildParams(params),
      });
      return data;
    },
  },

  jobs: {
    list: async (filters?: JobFilters) => {
      const { data } = await apiClient.get<PaginatedResponse<Job>>("/jobs", {
        params: buildParams(filters as Record<string, unknown>),
      });
      return data;
    },
    get: async (id: string) => {
      const { data } = await apiClient.get<Job>(`/jobs/${id}`);
      return data;
    },
    match: async (id: string) => {
      const { data } = await apiClient.get<JobMatch>(`/jobs/${id}/match`);
      return data;
    },
    discover: async () => {
      const { data } = await apiClient.post<{
        created: number;
        updated: number;
        errors: unknown[];
        fetched_unique: number;
      }>("/jobs/discover");
      return data;
    },
  },

  applications: {
    list: async (params?: {
      status?: string;
      q?: string;
      page?: number;
      page_size?: number;
      sort?: string;
    }) => {
      const { data } = await apiClient.get<PaginatedResponse<Application>>(
        "/applications",
        { params: buildParams(params) }
      );
      return data;
    },
    get: async (id: string) => {
      const { data } = await apiClient.get<Application>(`/applications/${id}`);
      return data;
    },
    create: async (payload: ApplicationCreate) => {
      const { data } = await apiClient.post<Application>("/applications", payload);
      return data;
    },
    update: async (id: string, payload: ApplicationUpdate) => {
      const { data } = await apiClient.patch<Application>(`/applications/${id}`, payload);
      return data;
    },
    delete: async (id: string) => {
      await apiClient.delete(`/applications/${id}`);
    },
  },

  resumes: {
    list: async () => {
      const { data } = await apiClient.get<Resume[]>("/resumes");
      return data;
    },
    get: async (id: string) => {
      const { data } = await apiClient.get<Resume>(`/resumes/${id}`);
      return data;
    },
    upload: async (file: File, title?: string) => {
      const form = new FormData();
      form.append("file", file);
      if (title) form.append("title", title);
      const { data } = await apiClient.post<Resume>("/resumes", form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      return data;
    },
    setDefault: async (id: string) => {
      const { data } = await apiClient.patch<Resume>(`/resumes/${id}`, {
        is_default: true,
      });
      return data;
    },
    delete: async (id: string) => {
      await apiClient.delete(`/resumes/${id}`);
    },
    download: async (id: string) => {
      const { data } = await apiClient.get<Blob>(`/resumes/${id}/download`, {
        responseType: "blob",
      });
      return data;
    },
  },

  coverLetters: {
    list: async (params?: { page?: number; page_size?: number }) => {
      const { data } = await apiClient.get<PaginatedResponse<CoverLetter>>(
        "/cover-letters",
        { params: buildParams(params) }
      );
      return data;
    },
    get: async (id: string) => {
      const { data } = await apiClient.get<CoverLetter>(`/cover-letters/${id}`);
      return data;
    },
    generate: async (payload: CoverLetterGenerateRequest) => {
      const { data } = await apiClient.post<CoverLetter>(
        "/cover-letters/generate",
        payload
      );
      return data;
    },
    update: async (id: string, payload: { markdown_content: string }) => {
      const { data } = await apiClient.patch<CoverLetter>(
        `/cover-letters/${id}`,
        payload
      );
      return data;
    },
    delete: async (id: string) => {
      await apiClient.delete(`/cover-letters/${id}`);
    },
    downloadPdf: async (id: string) => {
      const { data } = await apiClient.get<Blob>(`/cover-letters/${id}/pdf`, {
        responseType: "blob",
      });
      return data;
    },
  },

  emails: {
    list: async (params?: {
      q?: string;
      category?: string;
      page?: number;
      page_size?: number;
    }) => {
      const { data } = await apiClient.get<PaginatedResponse<EmailMessage>>(
        "/emails",
        { params: buildParams(params) }
      );
      return data;
    },
    get: async (id: string) => {
      const { data } = await apiClient.get<EmailMessage>(`/emails/${id}`);
      return data;
    },
    sync: async () => {
      const { data } = await apiClient.post<{ status: string; synced: number }>(
        "/emails/sync"
      );
      return data;
    },
    markRead: async (id: string) => {
      const { data } = await apiClient.patch<EmailMessage>(`/emails/${id}`, {
        is_read: true,
      });
      return data;
    },
    gmailConnect: async () => {
      const { data } = await apiClient.get<{ authorization_url: string }>("/gmail/connect");
      return data;
    },
    gmailStatus: async () => {
      const { data } = await apiClient.get<{ connected: boolean; email?: string | null }>(
        "/gmail/status"
      );
      return data;
    },
  },

  search: {
    query: async (q: string, types?: string[]) => {
      const { data } = await apiClient.get<SearchResponse>("/search", {
        params: buildParams({ q, types: types?.join(",") }),
      });
      return data;
    },
  },
};

export { API_BASE };
