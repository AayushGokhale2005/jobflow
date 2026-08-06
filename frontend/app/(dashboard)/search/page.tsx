"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { PageHeader } from "@/components/shared/page-header";
import { useSearch } from "@/hooks/use-search";
import { ApplyWizard } from "@/components/applications/apply-wizard";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { EmptyState } from "@/components/shared/empty-state";
import { Badge } from "@/components/ui/badge";

function SearchInner() {
  const router = useRouter();
  const params = useSearchParams();
  const initial = params.get("q") || "";
  const [q, setQ] = useState(initial);
  const [applyJobId, setApplyJobId] = useState<string | null>(null);
  const [applyHint, setApplyHint] = useState<{ title?: string; company?: string; url?: string }>();
  // Prefer jobs so "search for jobs" actually returns roles
  const { data, isLoading, isFetching } = useSearch(q, ["job", "company"]);

  useEffect(() => {
    setQ(params.get("q") || "");
  }, [params]);

  useEffect(() => {
    const handle = setTimeout(() => {
      const next = q.trim();
      const current = params.get("q") || "";
      if (next === current) return;
      const url = next ? `/search?q=${encodeURIComponent(next)}` : "/search";
      router.replace(url);
    }, 250);
    return () => clearTimeout(handle);
  }, [q, params, router]);

  return (
    <div className="animate-fade-in space-y-4">
      <PageHeader
        title="Search jobs"
        description="Find roles by title, company, or location — then apply with resume + cover letter."
      />
      <Input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="e.g. software engineer, stripe, remote…"
        className="max-w-xl"
        autoFocus
      />
      {q.trim().length > 0 && q.trim().length < 2 && (
        <p className="text-sm text-muted-foreground">Type at least 2 characters.</p>
      )}
      {isLoading || isFetching ? (
        <LoadingBlock rows={5} />
      ) : !q.trim() ? (
        <EmptyState title="Start typing" description="Search jobs and companies across discovered boards." />
      ) : !data?.results?.length ? (
        <EmptyState title="No results" description={`Nothing matched “${q}”. Try another title or company.`} />
      ) : (
        <ul className="space-y-3">
          {data.results.map((r) => (
            <li key={`${r.type}-${r.id}`} className="rounded-xl border border-border/60 bg-card/40 p-4">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <Badge variant="secondary">{r.type}</Badge>
                    <Link href={r.link} className="font-medium hover:text-teal-400">{r.title}</Link>
                  </div>
                  {r.subtitle && <p className="mt-1 text-sm text-muted-foreground">{r.subtitle}</p>}
                  {r.snippet && <p className="mt-2 text-sm text-muted-foreground line-clamp-2">{r.snippet}</p>}
                </div>
                {r.type === "job" && (
                  <Button
                    size="sm"
                    onClick={() => {
                      setApplyHint({
                        title: r.title,
                        company: typeof r.metadata?.company === "string" ? r.metadata.company : undefined,
                        url: typeof r.metadata?.url === "string" ? r.metadata.url : undefined,
                      });
                      setApplyJobId(r.id);
                    }}
                  >
                    Apply
                  </Button>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}

      {applyJobId && (
        <ApplyWizard
          open={!!applyJobId}
          onOpenChange={(o) => !o && setApplyJobId(null)}
          jobId={applyJobId}
          jobHint={applyHint}
        />
      )}
    </div>
  );
}

export default function SearchPage() {
  return (
    <Suspense fallback={<LoadingBlock rows={5} />}>
      <SearchInner />
    </Suspense>
  );
}
