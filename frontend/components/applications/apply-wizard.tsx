"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { CheckCircle2, Copy, ExternalLink, FileText, Upload } from "lucide-react";
import { useJob } from "@/hooks/use-jobs";
import { useResumes, useUploadResume } from "@/hooks/use-resumes";
import { useGenerateCoverLetter } from "@/hooks/use-cover-letters";
import { useCreateApplication } from "@/hooks/use-applications";
import { useSettings } from "@/hooks/use-settings";
import { api, getErrorMessage } from "@/lib/api";
import type { CoverLetter, Resume } from "@/lib/types";
import {
  Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { toast } from "sonner";
import Link from "next/link";

type Step = "resume" | "cover" | "approve" | "apply";

export function ApplyWizard({
  open,
  onOpenChange,
  jobId,
  jobHint,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  jobId: string;
  jobHint?: { title?: string; company?: string; url?: string };
}) {
  const router = useRouter();
  const { data: job } = useJob(jobId);
  const { data: resumes, refetch: refetchResumes } = useResumes();
  const { data: settings } = useSettings();
  const upload = useUploadResume();
  const generate = useGenerateCoverLetter();
  const createApp = useCreateApplication();
  const fileRef = useRef<HTMLInputElement>(null);

  const [step, setStep] = useState<Step>("resume");
  const [resumeId, setResumeId] = useState<string>("");
  const [letter, setLetter] = useState<CoverLetter | null>(null);
  const [markdown, setMarkdown] = useState("");
  const [busy, setBusy] = useState(false);

  const selectedResume: Resume | undefined = useMemo(
    () => (resumes || []).find((r) => r.id === resumeId),
    [resumes, resumeId]
  );

  useEffect(() => {
    if (!open) return;
    setStep("resume");
    setLetter(null);
    setMarkdown("");
    const list = resumes || [];
    const def = list.find((r) => r.is_default) || list[0];
    setResumeId(def?.id || "");
  }, [open, jobId]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!resumeId && resumes?.length) {
      const def = resumes.find((r) => r.is_default) || resumes[0];
      setResumeId(def.id);
    }
  }, [resumes, resumeId]);

  const resolvedTitle = job?.title || jobHint?.title || "Role";
  const company = job?.company?.name || jobHint?.company || "Company";
  const role = resolvedTitle;
  const jobUrl = job?.url || jobHint?.url || "";

  const prefill = useMemo(() => {
    const p = selectedResume?.parsed_data || {};
    return {
      full_name: (p.name as string) || "",
      email: (p.email as string) || "",
      phone: (p.phone as string) || "",
      summary: (p.summary as string) || "",
      skills: Array.isArray(p.skills) ? (p.skills as string[]).join(", ") : "",
      latest_role: Array.isArray(p.experience) && p.experience[0]
        ? [p.experience[0].title, p.experience[0].company].filter(Boolean).join(" @ ")
        : "",
      education: Array.isArray(p.education) && p.education[0]
        ? [p.education[0].degree, p.education[0].school].filter(Boolean).join(" · ")
        : "",
    };
  }, [selectedResume]);

  const copy = async (label: string, value: string) => {
    if (!value) {
      toast.error(`No ${label} found on resume`);
      return;
    }
    await navigator.clipboard.writeText(value);
    toast.success(`Copied ${label}`);
  };

  const onUpload = async (file?: File) => {
    if (!file) return;
    try {
      const res = await upload.mutateAsync({ file });
      await refetchResumes();
      setResumeId(res.id);
      toast.success("Resume uploaded");
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  const onGenerate = async () => {
    if (!resumeId) {
      toast.error("Select or upload a resume first");
      return;
    }
    if (!settings?.has_ollama_api_key) {
      toast.error("Add your Ollama Cloud API key in Settings first");
      return;
    }
    setBusy(true);
    try {
      const created = await generate.mutateAsync({
        company,
        role,
        job_id: jobId,
        resume_id: resumeId,
        tone: "professional",
      });
      setLetter(created);
      setMarkdown(created.markdown_content);
      setStep("approve");
      toast.success("Cover letter drafted");
    } catch (e) {
      toast.error(getErrorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const onApprove = async () => {
    if (!letter) return;
    setBusy(true);
    try {
      if (markdown.trim() && markdown !== letter.markdown_content) {
        const updated = await api.coverLetters.update(letter.id, { markdown_content: markdown });
        setLetter(updated);
      }
      setStep("apply");
    } catch (e) {
      toast.error(getErrorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const openAts = () => {
    if (!jobUrl) {
      toast.error("No external application URL for this job");
      return;
    }
    window.open(jobUrl, "_blank", "noopener,noreferrer");
  };

  const onMarkSubmitted = async () => {
    setBusy(true);
    try {
      const app = await createApp.mutateAsync({
        job_id: jobId,
        company_name: company,
        role,
        country: job?.country || null,
        status: "applied",
        resume_id: resumeId || null,
        cover_letter_id: letter?.id || null,
        job_url: jobUrl || null,
        applied_at: new Date().toISOString().slice(0, 10),
        notes: "Applied via JobFlow apply wizard",
      });
      toast.success("Application logged");
      onOpenChange(false);
      router.push(`/applications/${app.id}`);
    } catch (e) {
      toast.error(getErrorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const downloadResume = async () => {
    if (!selectedResume) return;
    try {
      const blob = await api.resumes.download(selectedResume.id);
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = selectedResume.original_filename || "resume.pdf";
      a.click();
      URL.revokeObjectURL(a.href);
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  const downloadCover = async () => {
    if (!letter) return;
    try {
      const blob = await api.coverLetters.downloadPdf(letter.id);
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `${role}-${company}-cover-letter.pdf`.replace(/\s+/g, "-");
      a.click();
      URL.revokeObjectURL(a.href);
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] max-w-2xl overflow-y-auto">
        <DialogHeader>
          <DialogTitle>Apply · {role}</DialogTitle>
          <DialogDescription>
            {company}
            {step === "resume" && " — choose a resume"}
            {step === "cover" && " — generate cover letter"}
            {step === "approve" && " — review & approve"}
            {step === "apply" && " — open the job form with your details ready"}
          </DialogDescription>
        </DialogHeader>

        <div className="flex flex-wrap gap-2 text-xs">
          {(["resume", "cover", "approve", "apply"] as Step[]).map((s) => (
            <Badge key={s} variant={step === s ? "default" : "secondary"} className="capitalize">
              {s}
            </Badge>
          ))}
        </div>

        {step === "resume" && (
          <div className="space-y-4">
            {!settings?.has_ollama_api_key && (
              <p className="rounded-lg border border-amber-500/30 bg-amber-500/5 px-3 py-2 text-sm text-muted-foreground">
                Paste your Ollama Cloud API key in{" "}
                <Link href="/settings" className="text-teal-400 hover:underline">Settings</Link>{" "}
                so we can draft a cover letter.
              </p>
            )}
            {(resumes || []).length === 0 ? (
              <div className="space-y-3 rounded-xl border border-dashed border-teal-500/40 bg-teal-500/5 p-4">
                <p className="text-sm">You don’t have a resume yet. Upload one to continue.</p>
                <input
                  ref={fileRef}
                  type="file"
                  accept=".pdf,.docx,application/pdf"
                  className="hidden"
                  onChange={(e) => onUpload(e.target.files?.[0])}
                />
                <Button onClick={() => fileRef.current?.click()} disabled={upload.isPending} className="gap-2">
                  <Upload className="h-4 w-4" />
                  {upload.isPending ? "Uploading…" : "Upload resume"}
                </Button>
              </div>
            ) : (
              <div className="space-y-2">
                <Label>Resume</Label>
                <div className="space-y-2">
                  {(resumes || []).map((r) => (
                    <button
                      key={r.id}
                      type="button"
                      onClick={() => setResumeId(r.id)}
                      className={`flex w-full items-center justify-between rounded-lg border px-3 py-2 text-left text-sm ${
                        resumeId === r.id ? "border-teal-500/60 bg-teal-500/10" : "border-border/60"
                      }`}
                    >
                      <span>
                        {r.title}
                        {r.is_default ? " · default" : ""}
                      </span>
                      {resumeId === r.id && <CheckCircle2 className="h-4 w-4 text-teal-400" />}
                    </button>
                  ))}
                </div>
                <input
                  ref={fileRef}
                  type="file"
                  accept=".pdf,.docx,application/pdf"
                  className="hidden"
                  onChange={(e) => onUpload(e.target.files?.[0])}
                />
                <Button type="button" variant="outline" size="sm" onClick={() => fileRef.current?.click()}>
                  Upload another
                </Button>
              </div>
            )}
            <DialogFooter>
              <Button
                onClick={() => setStep("cover")}
                disabled={!resumeId}
              >
                Continue
              </Button>
            </DialogFooter>
          </div>
        )}

        {step === "cover" && (
          <div className="space-y-4">
            <p className="text-sm text-muted-foreground">
              We’ll use your Ollama Cloud key and the selected resume to draft a cover letter for{" "}
              <strong>{role}</strong> at <strong>{company}</strong>.
            </p>
            <DialogFooter className="gap-2 sm:justify-between">
              <Button variant="outline" onClick={() => setStep("resume")}>Back</Button>
              <Button onClick={onGenerate} disabled={busy || generate.isPending}>
                {busy || generate.isPending ? "Generating…" : "Generate cover letter"}
              </Button>
            </DialogFooter>
          </div>
        )}

        {step === "approve" && (
          <div className="space-y-4">
            <Label>Cover letter (edit before approving)</Label>
            <Textarea rows={12} value={markdown} onChange={(e) => setMarkdown(e.target.value)} />
            <DialogFooter className="gap-2 sm:justify-between">
              <Button variant="outline" onClick={() => setStep("cover")}>Regenerate</Button>
              <Button onClick={onApprove} disabled={busy || !markdown.trim()}>
                Approve & prepare application
              </Button>
            </DialogFooter>
          </div>
        )}

        {step === "apply" && (
          <div className="space-y-4">
            <p className="text-sm text-muted-foreground">
              External job sites can’t be autofilled from JobFlow for security reasons. We scraped your resume
              and prepared everything — copy fields into the form, attach files, then mark as submitted.
            </p>

            <div className="grid gap-2 sm:grid-cols-2">
              {(
                [
                  ["Full name", prefill.full_name],
                  ["Email", prefill.email],
                  ["Phone", prefill.phone],
                  ["Latest role", prefill.latest_role],
                  ["Education", prefill.education],
                  ["Skills", prefill.skills],
                ] as const
              ).map(([label, value]) => (
                <div key={label} className="rounded-lg border border-border/60 bg-card/40 p-3">
                  <div className="mb-1 flex items-center justify-between gap-2">
                    <span className="text-xs text-muted-foreground">{label}</span>
                    <Button type="button" size="sm" variant="ghost" className="h-7 px-2" onClick={() => copy(label, value)}>
                      <Copy className="h-3.5 w-3.5" />
                    </Button>
                  </div>
                  <p className="truncate text-sm">{value || "—"}</p>
                </div>
              ))}
            </div>

            {prefill.summary && (
              <div className="rounded-lg border border-border/60 bg-card/40 p-3">
                <div className="mb-1 flex items-center justify-between">
                  <span className="text-xs text-muted-foreground">Summary</span>
                  <Button type="button" size="sm" variant="ghost" className="h-7 px-2" onClick={() => copy("Summary", prefill.summary)}>
                    <Copy className="h-3.5 w-3.5" />
                  </Button>
                </div>
                <p className="text-sm text-muted-foreground line-clamp-4">{prefill.summary}</p>
              </div>
            )}

            <div className="flex flex-wrap gap-2">
              <Button type="button" variant="outline" className="gap-2" onClick={downloadResume}>
                <FileText className="h-4 w-4" /> Download resume
              </Button>
              <Button type="button" variant="outline" className="gap-2" onClick={downloadCover}>
                <FileText className="h-4 w-4" /> Download cover letter PDF
              </Button>
              <Button type="button" className="gap-2" onClick={openAts}>
                Open job application <ExternalLink className="h-4 w-4" />
              </Button>
            </div>

            <DialogFooter className="gap-2 sm:justify-between">
              <Button variant="outline" onClick={() => setStep("approve")}>Back</Button>
              <Button onClick={onMarkSubmitted} disabled={busy || createApp.isPending}>
                {busy || createApp.isPending ? "Saving…" : "I submitted — log & redirect"}
              </Button>
            </DialogFooter>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}
