"use client";

import { PageHeader } from "@/components/shared/page-header";
import { JobList } from "@/components/jobs/job-list";
import { useDiscoverJobs } from "@/hooks/use-jobs";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";
import { getErrorMessage } from "@/lib/api";

export default function JobsPage() {
  const discover = useDiscoverJobs();

  return (
    <div className="animate-fade-in space-y-4">
      <PageHeader
        title="Jobs"
        description="Roles sync autonomously every hour. Refresh anytime."
        actions={
          <Button
            onClick={() =>
              discover.mutate(undefined, {
                onSuccess: (r) =>
                  toast.success(
                    `Discovery finished · ${r.created ?? 0} new · ${r.updated ?? 0} updated`
                  ),
                onError: (e) => toast.error(getErrorMessage(e)),
              })
            }
            disabled={discover.isPending}
          >
            {discover.isPending ? "Discovering…" : "Discover now"}
          </Button>
        }
      />
      <JobList />
    </div>
  );
}
