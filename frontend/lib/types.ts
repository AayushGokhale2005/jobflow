/** Shared TypeScript types matching JobFlow backend models & API. */

export type WorkMode = "remote" | "hybrid" | "onsite";

export type ApplicationStatus =
  | "draft"
  | "pending"
  | "applied"
  | "screening"
  | "online_assessment"
  | "interview"
  | "offer"
  | "rejected"
  | "withdrawn"
  | "accepted";

export type EmailCategory =
  | "confirmation"
  | "interview"
  | "assessment"
  | "rejection"
  | "offer"
  | "other"
  | "unclassified";

export type NotificationType =
  | "new_matching_job"
  | "interview_invitation"
  | "assessment_deadline"
  | "application_reminder"
  | "daily_summary"
  | "system";

export type ATSProvider =
  | "greenhouse"
  | "lever"
  | "ashby"
  | "smartrecruiters"
  | "bamboohr"
  | "workable"
  | "custom";

export type OAuthProvider = "google" | "github";

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface User {
  id: string;
  email: string;
  full_name: string | null;
  avatar_url: string | null;
  role: string;
  is_active: boolean;
  last_login_at: string | null;
  created_at: string;
  updated_at: string;
  profile?: Profile | null;
  settings?: UserSettings | null;
}

export interface Profile {
  id: string;
  user_id: string;
  preferred_role: string | null;
  preferred_countries: string[];
  preferred_cities: string[];
  work_modes: WorkMode[];
  expected_salary_min: number | null;
  expected_salary_max: number | null;
  salary_currency: string;
  years_of_experience: number | null;
  visa_sponsorship_required: boolean;
  linkedin_url: string | null;
  github_url: string | null;
  portfolio_url: string | null;
  default_resume_id: string | null;
  bio: string | null;
  skills: string[];
  created_at: string;
  updated_at: string;
}

export interface ProfileUpdate {
  preferred_role?: string | null;
  preferred_countries?: string[];
  preferred_cities?: string[];
  work_modes?: WorkMode[];
  expected_salary_min?: number | null;
  expected_salary_max?: number | null;
  salary_currency?: string;
  years_of_experience?: number | null;
  visa_sponsorship_required?: boolean;
  linkedin_url?: string | null;
  github_url?: string | null;
  portfolio_url?: string | null;
  default_resume_id?: string | null;
  bio?: string | null;
  skills?: string[];
  full_name?: string | null;
}

export interface UserSettings {
  id: string;
  user_id: string;
  has_ollama_api_key: boolean;
  default_ai_model: string;
  resume_template: string;
  cover_letter_template: string;
  email_sync_frequency_minutes: number;
  notify_new_matching_jobs: boolean;
  notify_interview_invitations: boolean;
  notify_assessment_deadlines: boolean;
  notify_application_reminders: boolean;
  notify_daily_summary: boolean;
  dark_mode: boolean;
  timezone: string;
  created_at: string;
  updated_at: string;
}

export interface UserSettingsUpdate {
  ollama_api_key?: string | null;
  default_ai_model?: string;
  resume_template?: string;
  cover_letter_template?: string;
  email_sync_frequency_minutes?: number;
  notify_new_matching_jobs?: boolean;
  notify_interview_invitations?: boolean;
  notify_assessment_deadlines?: boolean;
  notify_application_reminders?: boolean;
  notify_daily_summary?: boolean;
  dark_mode?: boolean;
  timezone?: string;
}

export interface Company {
  id: string;
  name: string;
  slug: string;
  website: string | null;
  careers_url: string | null;
  ats_provider: ATSProvider | null;
  logo_url: string | null;
  description: string | null;
  headquarters_country: string | null;
  headquarters_city: string | null;
}

export interface Job {
  id: string;
  company_id: string;
  company?: Company;
  external_id: string;
  ats_provider: ATSProvider;
  title: string;
  description: string | null;
  description_html: string | null;
  url: string;
  location: string | null;
  country: string | null;
  city: string | null;
  work_mode: WorkMode | null;
  salary_min: number | null;
  salary_max: number | null;
  salary_currency: string | null;
  technologies: string[];
  required_skills: string[];
  years_experience_min: number | null;
  visa_sponsorship: boolean | null;
  posted_at: string | null;
  is_active: boolean;
  match_score?: number | null;
  match?: JobMatch | null;
  created_at: string;
  updated_at: string;
}

export interface JobMatch {
  id: string;
  user_id: string;
  job_id: string;
  score: number;
  explanation: {
    summary?: string;
    strengths?: string[];
    gaps?: string[];
    skill_overlap?: string[];
    [key: string]: unknown;
  };
  factors: {
    skills?: number;
    experience?: number;
    location?: number;
    salary?: number;
    work_mode?: number;
    [key: string]: unknown;
  };
  created_at: string;
  updated_at: string;
}

export interface JobFilters {
  q?: string;
  country?: string;
  role?: string;
  work_mode?: WorkMode | "";
  salary_min?: number;
  salary_max?: number;
  posted_after?: string;
  remote?: boolean;
  page?: number;
  page_size?: number;
  sort?: "match" | "posted_at" | "salary";
}

export interface Application {
  id: string;
  user_id: string;
  job_id: string | null;
  job?: Job | null;
  company_name: string;
  role: string;
  country: string | null;
  applied_at: string | null;
  status: ApplicationStatus;
  resume_id: string | null;
  resume_version_id: string | null;
  cover_letter_id: string | null;
  job_url: string | null;
  recruiter_name: string | null;
  recruiter_email: string | null;
  notes: string | null;
  match_score: number | null;
  timeline?: ApplicationTimeline[];
  created_at: string;
  updated_at: string;
}

export interface ApplicationTimeline {
  id: string;
  application_id: string;
  from_status: ApplicationStatus | null;
  to_status: ApplicationStatus;
  note: string | null;
  source: "manual" | "email" | "system";
  created_at: string;
}

export interface ApplicationCreate {
  job_id?: string | null;
  company_name: string;
  role: string;
  country?: string | null;
  applied_at?: string | null;
  status?: ApplicationStatus;
  resume_id?: string | null;
  cover_letter_id?: string | null;
  job_url?: string | null;
  recruiter_name?: string | null;
  recruiter_email?: string | null;
  notes?: string | null;
}

export interface ApplicationUpdate {
  company_name?: string;
  role?: string;
  country?: string | null;
  applied_at?: string | null;
  status?: ApplicationStatus;
  resume_id?: string | null;
  cover_letter_id?: string | null;
  job_url?: string | null;
  recruiter_name?: string | null;
  recruiter_email?: string | null;
  notes?: string | null;
}

export interface Resume {
  id: string;
  user_id: string;
  title: string;
  original_filename: string;
  content_type: string;
  file_size_bytes: number;
  is_default: boolean;
  parsed_data: {
    name?: string;
    email?: string;
    phone?: string;
    skills?: string[];
    experience?: Array<{
      title?: string;
      company?: string;
      start?: string;
      end?: string;
      description?: string;
    }>;
    education?: Array<{
      school?: string;
      degree?: string;
      year?: string;
    }>;
    summary?: string;
    [key: string]: unknown;
  };
  raw_text: string | null;
  created_at: string;
  updated_at: string;
}

export interface CoverLetter {
  id: string;
  user_id: string;
  application_id: string | null;
  company: string;
  role: string;
  markdown_content: string;
  html_content: string | null;
  pdf_storage_key: string | null;
  model_used: string | null;
  prompt_version: string;
  status: "pending" | "completed" | "failed";
  created_at: string;
  updated_at: string;
}

export interface CoverLetterGenerateRequest {
  company: string;
  role: string;
  job_id?: string | null;
  application_id?: string | null;
  resume_id?: string | null;
  tone?: "professional" | "enthusiastic" | "concise";
  extra_notes?: string | null;
  job_description?: string | null;
}

export interface EmailMessage {
  id: string;
  user_id: string;
  application_id: string | null;
  gmail_message_id: string;
  gmail_thread_id: string | null;
  subject: string;
  sender: string;
  recipients: string[];
  snippet: string | null;
  body_text: string | null;
  body_html: string | null;
  category: EmailCategory;
  classification_confidence: number | null;
  received_at: string;
  is_read: boolean;
  labels: string[];
  created_at: string;
  updated_at: string;
}

export interface Notification {
  id: string;
  user_id: string;
  type: NotificationType;
  title: string;
  body: string;
  link: string | null;
  is_read: boolean;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface DashboardStats {
  total_applications: number;
  applications_today: number;
  interviews: number;
  online_assessments: number;
  rejections: number;
  pending: number;
  offers?: number;
  response_rate?: number;
}

export interface AnalyticsOverview {
  stats: DashboardStats;
  applications_over_time: Array<{ date: string; count: number; status?: string }>;
  status_breakdown: Array<{ status: ApplicationStatus; count: number }>;
  top_companies: Array<{ company: string; count: number }>;
  match_score_distribution: Array<{ bucket: string; count: number }>;
  email_activity: Array<{ date: string; count: number; category?: EmailCategory }>;
  conversion_funnel: Array<{ stage: string; count: number }>;
}

export interface SearchResultItem {
  id: string;
  type: "job" | "company" | "application" | "email" | "cover_letter";
  title: string;
  subtitle: string | null;
  snippet: string | null;
  score: number;
  link: string;
  metadata?: Record<string, unknown>;
}

export interface SearchResponse {
  query: string;
  results: SearchResultItem[];
  total: number;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name?: string;
}

export interface ApiError {
  detail: string | Array<{ loc: (string | number)[]; msg: string; type: string }>;
}
