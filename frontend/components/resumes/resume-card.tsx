"use client";

import { FileText, Star, Trash2 } from "lucide-react";
import type { Resume } from "@/lib/types";
import { useDeleteResume, useSetDefaultResume } from "@/hooks/use-resumes";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { toast } from "sonner";
import { getErrorMessage } from "@/lib/api";

export function ResumeCard({
  resume, onSelect,
}: { resume: Resume; onSelect?: (r: Resume) => void }) {
  const setDefault = useSetDefaultResume();
  const remove = useDeleteResume();

  return (
    <div className="rounded-xl border border-border/60 bg-card/50 p-4">
      <div className="flex items-start justify-between gap-3">
        <button type="button" className="flex min-w-0 items-start gap-3 text-left" onClick={() => onSelect?.(resume)}>
          <div className="rounded-lg bg-teal-500/15 p-2 text-teal-400">
            <FileText className="h-4 w-4" />
          </div>
          <div className="min-w-0">
            <p className="truncate font-medium">{resume.title}</p>
            <p className="truncate text-xs text-muted-foreground">{resume.original_filename}</p>
            {resume.is_default && <Badge className="mt-2" variant="secondary">Default</Badge>}
          </div>
        </button>
        <div className="flex gap-1">
          {!resume.is_default && (
            <Button
              size="icon"
              variant="ghost"
              title="Set default"
              onClick={() =>
                setDefault.mutate(resume.id, {
                  onSuccess: () => toast.success("Default resume updated"),
                  onError: (e) => toast.error(getErrorMessage(e)),
                })
              }
            >
              <Star className="h-4 w-4" />
            </Button>
          )}
          <Button
            size="icon"
            variant="ghost"
            onClick={() =>
              remove.mutate(resume.id, {
                onSuccess: () => toast.success("Resume deleted"),
                onError: (e) => toast.error(getErrorMessage(e)),
              })
            }
          >
            <Trash2 className="h-4 w-4 text-rose-400" />
          </Button>
        </div>
      </div>
    </div>
  );
}
