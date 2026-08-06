"use client";

import { useState } from "react";
import Link from "next/link";
import { MapPin, Building2, ExternalLink } from "lucide-react";
import type { Job } from "@/lib/types";
import { formatSalaryRange } from "@/lib/utils";
import { MatchScore } from "./match-score";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ApplyWizard } from "@/components/applications/apply-wizard";

export function JobCard({ job }: { job: Job }) {
  const [applyOpen, setApplyOpen] = useState(false);

  return (
    <article className="rounded-xl border border-border/60 bg-card/50 p-4 transition hover:border-teal-500/40">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <Link href={`/jobs/${job.id}`} className="font-medium hover:text-teal-400">
            {job.title}
          </Link>
          <p className="mt-1 flex items-center gap-1.5 text-sm text-muted-foreground">
            <Building2 className="h-3.5 w-3.5" />
            {job.company?.name || "Company"}
          </p>
        </div>
        <MatchScore score={job.match_score ?? job.match?.score} />
      </div>
      <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
        {(job.location || job.country) && (
          <span className="inline-flex items-center gap-1">
            <MapPin className="h-3 w-3" />
            {job.location || [job.city, job.country].filter(Boolean).join(", ")}
          </span>
        )}
        {job.work_mode && <Badge variant="secondary" className="capitalize">{job.work_mode}</Badge>}
        <span>{formatSalaryRange(job.salary_min, job.salary_max, job.salary_currency || "USD")}</span>
      </div>
      {job.technologies?.length > 0 && (
        <div className="mt-3 flex flex-wrap gap-1.5">
          {job.technologies.slice(0, 6).map((t) => (
            <Badge key={t} variant="outline" className="text-[10px]">{t}</Badge>
          ))}
        </div>
      )}
      <div className="mt-4 flex flex-wrap gap-2">
        <Button size="sm" onClick={() => setApplyOpen(true)}>
          Apply
        </Button>
        <Button asChild size="sm" variant="outline">
          <Link href={`/jobs/${job.id}`}>Details</Link>
        </Button>
        <Button asChild size="sm" variant="ghost">
          <a href={job.url} target="_blank" rel="noreferrer">
            Open <ExternalLink className="h-3 w-3" />
          </a>
        </Button>
      </div>
      <ApplyWizard
        open={applyOpen}
        onOpenChange={setApplyOpen}
        jobId={job.id}
        jobHint={{ title: job.title, company: job.company?.name, url: job.url }}
      />
    </article>
  );
}
