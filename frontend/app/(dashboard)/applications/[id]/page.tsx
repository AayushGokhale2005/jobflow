"use client";

import { use } from "react";
import { format } from "date-fns";
import { useApplication, useUpdateApplication } from "@/hooks/use-applications";
import { PageHeader } from "@/components/shared/page-header";
import { StatusBadge } from "@/components/applications/status-badge";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { APPLICATION_STATUSES } from "@/lib/constants";
import { statusLabel } from "@/lib/utils";
import type { ApplicationStatus } from "@/lib/types";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { toast } from "sonner";

export default function ApplicationDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const { data: app, isLoading } = useApplication(id);
  const update = useUpdateApplication();

  if (isLoading) return <LoadingBlock rows={6} />;
  if (!app) return <p className="text-muted-foreground">Application not found.</p>;

  return (
    <div className="animate-fade-in space-y-6">
      <PageHeader title={app.company_name} description={app.role} />
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-4 rounded-xl border border-border/60 bg-card/40 p-5">
          <div className="flex items-center gap-3">
            <StatusBadge status={app.status} />
            <Select
              value={app.status}
              onValueChange={(v) =>
                update.mutate(
                  { id: app.id, payload: { status: v as ApplicationStatus } },
                  { onSuccess: () => toast.success("Status updated") }
                )
              }
            >
              <SelectTrigger className="w-48"><SelectValue /></SelectTrigger>
              <SelectContent>
                {APPLICATION_STATUSES.map((s) => (
                  <SelectItem key={s} value={s}>{statusLabel(s)}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <dl className="grid gap-3 text-sm sm:grid-cols-2">
            <div><dt className="text-muted-foreground">Country</dt><dd>{app.country || "—"}</dd></div>
            <div>
              <dt className="text-muted-foreground">Applied</dt>
              <dd>{app.applied_at ? format(new Date(app.applied_at), "MMM d, yyyy") : "—"}</dd>
            </div>
            <div><dt className="text-muted-foreground">Recruiter</dt><dd>{app.recruiter_name || "—"}</dd></div>
            <div>
              <dt className="text-muted-foreground">Match</dt>
              <dd>{app.match_score != null ? `${Math.round(app.match_score)}%` : "—"}</dd>
            </div>
          </dl>
          {app.notes && <p className="text-sm text-muted-foreground whitespace-pre-wrap">{app.notes}</p>}
          {app.job_url && (
            <a href={app.job_url} className="text-sm text-teal-400 hover:underline" target="_blank" rel="noreferrer">
              Job posting
            </a>
          )}
          <div className="flex flex-wrap gap-3 text-sm">
            {app.resume_id && (
              <a href="/resumes" className="text-teal-400 hover:underline">Resume linked</a>
            )}
            {app.cover_letter_id && (
              <a href="/cover-letters" className="text-teal-400 hover:underline">Cover letter linked</a>
            )}
          </div>
        </div>
        <div className="rounded-xl border border-border/60 bg-card/40 p-5">
          <h3 className="mb-4 font-medium">Timeline</h3>
          <ol className="space-y-3">
            {(app.timeline || []).map((t) => (
              <li key={t.id} className="border-l-2 border-teal-500/40 pl-3 text-sm">
                <p className="font-medium">{statusLabel(t.to_status)}</p>
                <p className="text-xs text-muted-foreground">
                  {format(new Date(t.created_at), "MMM d, yyyy HH:mm")} · {t.source}
                </p>
                {t.note && <p className="mt-1 text-muted-foreground">{t.note}</p>}
              </li>
            ))}
            {!app.timeline?.length && (
              <li className="text-sm text-muted-foreground">No status changes yet.</li>
            )}
          </ol>
        </div>
      </div>
    </div>
  );
}
