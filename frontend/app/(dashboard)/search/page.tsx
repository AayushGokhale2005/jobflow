"use client";

import { Suspense, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { PageHeader } from "@/components/shared/page-header";
import { useSearch } from "@/hooks/use-search";
import { Input } from "@/components/ui/input";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { EmptyState } from "@/components/shared/empty-state";
import { Badge } from "@/components/ui/badge";

function SearchInner() {
  const params = useSearchParams();
  const initial = params.get("q") || "";
  const [q, setQ] = useState(initial);
  const { data, isLoading, isFetching } = useSearch(q);

  return (
    <div className="animate-fade-in space-y-4">
      <PageHeader title="Search" description="Semantic-ready full-text search across jobs, apps, and emails." />
      <Input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="Search JobFlow…"
        className="max-w-xl"
      />
      {isLoading || isFetching ? (
        <LoadingBlock rows={5} />
      ) : !q.trim() ? (
        <EmptyState title="Start typing" description="Search jobs, companies, applications, emails, and cover letters." />
      ) : !data?.results?.length ? (
        <EmptyState title="No results" description={`Nothing matched “${q}”.`} />
      ) : (
        <ul className="space-y-3">
          {data.results.map((r) => (
            <li key={`${r.type}-${r.id}`} className="rounded-xl border border-border/60 bg-card/40 p-4">
              <div className="flex items-center gap-2">
                <Badge variant="secondary">{r.type}</Badge>
                <Link href={r.link} className="font-medium hover:text-teal-400">{r.title}</Link>
              </div>
              {r.subtitle && <p className="mt-1 text-sm text-muted-foreground">{r.subtitle}</p>}
              {r.snippet && <p className="mt-2 text-sm text-muted-foreground line-clamp-2">{r.snippet}</p>}
            </li>
          ))}
        </ul>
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
