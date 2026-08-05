"use client";

import type { Resume } from "@/lib/types";
import { Badge } from "@/components/ui/badge";

export function ParsedResumeView({ resume }: { resume: Resume }) {
  const data = resume.parsed_data || {};
  return (
    <div className="space-y-6 rounded-xl border border-border/60 bg-card/40 p-5">
      <div>
        <h3 className="font-serif text-xl">{data.name || resume.title}</h3>
        <p className="text-sm text-muted-foreground">
          {[data.email, data.phone].filter(Boolean).join(" · ")}
        </p>
      </div>
      {data.summary && (
        <section>
          <h4 className="mb-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground">Summary</h4>
          <p className="text-sm leading-relaxed text-muted-foreground">{String(data.summary)}</p>
        </section>
      )}
      {!!data.skills?.length && (
        <section>
          <h4 className="mb-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground">Skills</h4>
          <div className="flex flex-wrap gap-1.5">
            {data.skills.map((s) => (
              <Badge key={s} variant="outline">{s}</Badge>
            ))}
          </div>
        </section>
      )}
      {!!data.experience?.length && (
        <section>
          <h4 className="mb-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground">Experience</h4>
          <ul className="space-y-3">
            {data.experience.map((exp, i) => (
              <li key={i} className="text-sm">
                <p className="font-medium">{exp.title} · {exp.company}</p>
                <p className="text-xs text-muted-foreground">{[exp.start, exp.end].filter(Boolean).join(" – ")}</p>
                {exp.description && <p className="mt-1 text-muted-foreground">{exp.description}</p>}
              </li>
            ))}
          </ul>
        </section>
      )}
      {!!data.education?.length && (
        <section>
          <h4 className="mb-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground">Education</h4>
          <ul className="space-y-2">
            {data.education.map((ed, i) => (
              <li key={i} className="text-sm">
                <p className="font-medium">{ed.degree} · {ed.school}</p>
                {ed.year && <p className="text-xs text-muted-foreground">{ed.year}</p>}
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
