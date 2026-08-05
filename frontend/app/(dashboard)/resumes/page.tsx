"use client";

import { useState } from "react";
import { PageHeader } from "@/components/shared/page-header";
import { ResumeUpload } from "@/components/resumes/resume-upload";
import { ResumeCard } from "@/components/resumes/resume-card";
import { ParsedResumeView } from "@/components/resumes/parsed-resume-view";
import { useResumes } from "@/hooks/use-resumes";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { EmptyState } from "@/components/shared/empty-state";
import type { Resume } from "@/lib/types";

export default function ResumesPage() {
  const { data, isLoading } = useResumes();
  const [selected, setSelected] = useState<Resume | null>(null);

  return (
    <div className="animate-fade-in space-y-6">
      <PageHeader title="Resumes" description="Upload PDF or DOCX. We parse skills, experience, and education." />
      <ResumeUpload />
      {isLoading ? (
        <LoadingBlock rows={4} />
      ) : !data?.length ? (
        <EmptyState title="No resumes yet" description="Upload your first resume to unlock matching." />
      ) : (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="space-y-3">
            {data.map((r) => (
              <ResumeCard key={r.id} resume={r} onSelect={setSelected} />
            ))}
          </div>
          {(selected || data[0]) && <ParsedResumeView resume={selected || data[0]} />}
        </div>
      )}
    </div>
  );
}
