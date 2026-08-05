"use client";

import { useRef, useState } from "react";
import { Upload } from "lucide-react";
import { useUploadResume } from "@/hooks/use-resumes";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { toast } from "sonner";
import { getErrorMessage } from "@/lib/api";

export function ResumeUpload({ onUploaded }: { onUploaded?: () => void }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [title, setTitle] = useState("");
  const upload = useUploadResume();

  const onFile = async (file: File | undefined) => {
    if (!file) return;
    try {
      await upload.mutateAsync({ file, title: title || undefined });
      toast.success("Resume uploaded and parsed");
      setTitle("");
      if (inputRef.current) inputRef.current.value = "";
      onUploaded?.();
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  return (
    <div className="rounded-xl border border-dashed border-teal-500/40 bg-teal-500/5 p-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end">
        <div className="flex-1 space-y-2">
          <Label htmlFor="resume-title">Title (optional)</Label>
          <Input
            id="resume-title"
            placeholder="Software Engineer – 2026"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="resume-file">PDF or DOCX</Label>
          <Input
            id="resume-file"
            ref={inputRef}
            type="file"
            accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            onChange={(e) => onFile(e.target.files?.[0])}
            disabled={upload.isPending}
          />
        </div>
        <Button
          type="button"
          disabled={upload.isPending}
          onClick={() => inputRef.current?.click()}
          className="gap-2"
        >
          <Upload className="h-4 w-4" />
          {upload.isPending ? "Uploading…" : "Upload"}
        </Button>
      </div>
    </div>
  );
}
