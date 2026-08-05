"use client";

import { useState } from "react";
import { useJobs } from "@/hooks/use-jobs";
import type { JobFilters } from "@/lib/types";
import { JobFiltersBar } from "./job-filters";
import { JobCard } from "./job-card";
import { EmptyState } from "@/components/shared/empty-state";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { Button } from "@/components/ui/button";

export function JobList() {
  const [filters, setFilters] = useState<JobFilters>({ page: 1, page_size: 12, sort: "match" });
  const { data, isLoading, isError } = useJobs(filters);

  return (
    <div className="space-y-4">
      <JobFiltersBar filters={filters} onChange={setFilters} />
      {isLoading ? (
        <LoadingBlock rows={6} />
      ) : isError ? (
        <p className="text-sm text-muted-foreground">Unable to load jobs.</p>
      ) : !data?.items.length ? (
        <EmptyState
          title="No matching jobs"
          description="Adjust filters or wait for the discovery pipeline to sync new roles."
        />
      ) : (
        <>
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {data.items.map((job) => (
              <JobCard key={job.id} job={job} />
            ))}
          </div>
          <div className="flex items-center justify-between pt-2">
            <p className="text-sm text-muted-foreground">
              {data.total} jobs · page {data.page} of {data.pages}
            </p>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={data.page <= 1}
                onClick={() => setFilters((f) => ({ ...f, page: (f.page || 1) - 1 }))}
              >
                Previous
              </Button>
              <Button
                variant="outline"
                size="sm"
                disabled={data.page >= data.pages}
                onClick={() => setFilters((f) => ({ ...f, page: (f.page || 1) + 1 }))}
              >
                Next
              </Button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
