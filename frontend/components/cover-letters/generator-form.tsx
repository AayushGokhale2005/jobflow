"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useGenerateCoverLetter } from "@/hooks/use-cover-letters";
import { useResumes } from "@/hooks/use-resumes";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { toast } from "sonner";
import { getErrorMessage } from "@/lib/api";
import type { CoverLetter } from "@/lib/types";

const schema = z.object({
  company: z.string().min(1),
  role: z.string().min(1),
  resume_id: z.string().optional(),
  tone: z.enum(["professional", "enthusiastic", "concise"]).default("professional"),
  extra_notes: z.string().optional(),
});

type FormValues = z.infer<typeof schema>;

export function CoverLetterGeneratorForm({
  onGenerated,
}: { onGenerated?: (letter: CoverLetter) => void }) {
  const generate = useGenerateCoverLetter();
  const { data: resumes } = useResumes();
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { company: "", role: "", tone: "professional", extra_notes: "" },
  });

  const onSubmit = form.handleSubmit(async (values) => {
    try {
      const letter = await generate.mutateAsync({
        company: values.company,
        role: values.role,
        resume_id: values.resume_id || null,
        tone: values.tone,
        extra_notes: values.extra_notes || null,
      });
      toast.success("Cover letter generated");
      onGenerated?.(letter);
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  });

  return (
    <form onSubmit={onSubmit} className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="space-y-2">
          <Label>Company</Label>
          <Input {...form.register("company")} />
        </div>
        <div className="space-y-2">
          <Label>Role</Label>
          <Input {...form.register("role")} />
        </div>
        <div className="space-y-2">
          <Label>Resume</Label>
          <Select
            value={form.watch("resume_id") || "default"}
            onValueChange={(v) => form.setValue("resume_id", v === "default" ? undefined : v)}
          >
            <SelectTrigger><SelectValue placeholder="Default resume" /></SelectTrigger>
            <SelectContent>
              <SelectItem value="default">Default resume</SelectItem>
              {(resumes ?? []).map((r) => (
                <SelectItem key={r.id} value={r.id}>{r.title}</SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <div className="space-y-2">
          <Label>Tone</Label>
          <Select
            value={form.watch("tone")}
            onValueChange={(v) => form.setValue("tone", v as FormValues["tone"])}
          >
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value="professional">Professional</SelectItem>
              <SelectItem value="enthusiastic">Enthusiastic</SelectItem>
              <SelectItem value="concise">Concise</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>
      <div className="space-y-2">
        <Label>Extra notes</Label>
        <Textarea rows={3} {...form.register("extra_notes")} placeholder="Projects or angles to emphasize…" />
      </div>
      <Button type="submit" disabled={generate.isPending}>
        {generate.isPending ? "Generating…" : "Generate cover letter"}
      </Button>
    </form>
  );
}
