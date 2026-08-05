import type { ApplicationStatus, EmailCategory, WorkMode } from "./types";

export const APPLICATION_STATUSES: ApplicationStatus[] = [
  "draft",
  "pending",
  "applied",
  "screening",
  "online_assessment",
  "interview",
  "offer",
  "rejected",
  "withdrawn",
  "accepted",
];

export const KANBAN_COLUMNS: ApplicationStatus[] = [
  "pending",
  "applied",
  "screening",
  "online_assessment",
  "interview",
  "offer",
  "rejected",
];

export const WORK_MODES: WorkMode[] = ["remote", "hybrid", "onsite"];

export const EMAIL_CATEGORIES: EmailCategory[] = [
  "confirmation",
  "interview",
  "assessment",
  "rejection",
  "offer",
  "other",
  "unclassified",
];

export const STATUS_COLORS: Record<ApplicationStatus, string> = {
  draft: "bg-slate-500/15 text-slate-300 border-slate-500/30",
  pending: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  applied: "bg-sky-500/15 text-sky-300 border-sky-500/30",
  screening: "bg-cyan-500/15 text-cyan-300 border-cyan-500/30",
  online_assessment: "bg-indigo-500/15 text-indigo-300 border-indigo-500/30",
  interview: "bg-teal-500/15 text-teal-300 border-teal-500/30",
  offer: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  rejected: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  withdrawn: "bg-zinc-500/15 text-zinc-300 border-zinc-500/30",
  accepted: "bg-teal-500/20 text-teal-200 border-teal-500/40",
};

export const EMAIL_CATEGORY_COLORS: Record<EmailCategory, string> = {
  confirmation: "bg-sky-500/15 text-sky-300",
  interview: "bg-teal-500/15 text-teal-300",
  assessment: "bg-indigo-500/15 text-indigo-300",
  rejection: "bg-rose-500/15 text-rose-300",
  offer: "bg-emerald-500/15 text-emerald-300",
  other: "bg-slate-500/15 text-slate-300",
  unclassified: "bg-zinc-500/15 text-zinc-400",
};
