"use client";

import { PageHeader } from "@/components/shared/page-header";
import { JobList } from "@/components/jobs/job-list";

export default function JobsPage() {
  return (
    <div className="animate-fade-in space-y-4">
      <PageHeader
        title="Jobs"
        description="Discover roles matched to your profile and resume."
      />
      <JobList />
    </div>
  );
}
