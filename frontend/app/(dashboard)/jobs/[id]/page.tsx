"use client";

import { use, useState } from "react";
import { ExternalLink } from "lucide-react";
import { useJob, useJobMatch } from "@/hooks/use-jobs";
import { PageHeader } from "@/components/shared/page-header";
import { MatchScore } from "@/components/jobs/match-score";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { formatSalaryRange } from "@/lib/utils";
import { ApplyWizard } from "@/components/applications/apply-wizard";

export default function JobDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const { data: job, isLoading } = useJob(id);
  const { data: match } = useJobMatch(id);
  const [applyOpen, setApplyOpen] = useState(false);

  if (isLoading) return <LoadingBlock rows={8} />;
  if (!job) return <p className="text-muted-foreground">Job not found.</p>;

  const score = match?.score ?? job.match_score;

  return (
    <div className="animate-fade-in space-y-6">
      <PageHeader
        title={job.title}
        description={job.company?.name || undefined}
        actions={
          <div className="flex flex-wrap gap-2">
            <Button onClick={() => setApplyOpen(true)}>Apply with JobFlow</Button>
            <Button asChild variant="outline">
              <a href={job.url} target="_blank" rel="noreferrer" className="gap-2">
                Open posting <ExternalLink className="h-4 w-4" />
              </a>
            </Button>
          </div>
        }
      />
      <div className="grid gap-6 lg:grid-cols-[1fr_280px]">
        <div className="space-y-4 rounded-xl border border-border/60 bg-card/40 p-5">
          <div className="flex flex-wrap gap-2 text-sm text-muted-foreground">
            <span>{job.location || [job.city, job.country].filter(Boolean).join(", ") || "Location TBD"}</span>
            {job.work_mode && <Badge variant="secondary" className="capitalize">{job.work_mode}</Badge>}
            <span>{formatSalaryRange(job.salary_min, job.salary_max, job.salary_currency || "USD")}</span>
          </div>
          {job.technologies?.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {job.technologies.map((t) => (
                <Badge key={t} variant="outline">{t}</Badge>
              ))}
            </div>
          )}
          <div
            className="prose prose-invert max-w-none text-sm text-muted-foreground"
            dangerouslySetInnerHTML={{
              __html: job.description_html || job.description?.replace(/\n/g, "<br/>") || "<p>No description.</p>",
            }}
          />
        </div>
        <aside className="space-y-4">
          <div className="rounded-xl border border-border/60 bg-card/40 p-5 text-center">
            <p className="mb-2 text-sm text-muted-foreground">Compatibility</p>
            <MatchScore score={score} size="lg" />
            {match?.explanation?.summary && (
              <p className="mt-3 text-left text-sm text-muted-foreground">{match.explanation.summary}</p>
            )}
            {match?.explanation?.strengths?.length ? (
              <ul className="mt-3 space-y-1 text-left text-xs text-teal-300/90">
                {match.explanation.strengths.map((s) => (
                  <li key={s}>+ {s}</li>
                ))}
              </ul>
            ) : null}
            {match?.explanation?.gaps?.length ? (
              <ul className="mt-2 space-y-1 text-left text-xs text-amber-300/90">
                {match.explanation.gaps.map((g) => (
                  <li key={g}>– {g}</li>
                ))}
              </ul>
            ) : null}
          </div>
          <Button className="w-full" onClick={() => setApplyOpen(true)}>
            Apply with JobFlow
          </Button>
        </aside>
      </div>
      <ApplyWizard
        open={applyOpen}
        onOpenChange={setApplyOpen}
        jobId={job.id}
        jobHint={{ title: job.title, company: job.company?.name, url: job.url }}
      />
    </div>
  );
}
