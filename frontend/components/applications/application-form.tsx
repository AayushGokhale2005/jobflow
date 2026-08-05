"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useCreateApplication } from "@/hooks/use-applications";
import { APPLICATION_STATUSES } from "@/lib/constants";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { toast } from "sonner";
import { getErrorMessage } from "@/lib/api";
import { statusLabel } from "@/lib/utils";

const schema = z.object({
  company_name: z.string().min(1, "Required"),
  role: z.string().min(1, "Required"),
  country: z.string().optional(),
  job_url: z.string().url().optional().or(z.literal("")),
  status: z.string().default("pending"),
  notes: z.string().optional(),
  applied_at: z.string().optional(),
});

type FormValues = z.infer<typeof schema>;

export function ApplicationForm({ onSuccess }: { onSuccess?: () => void }) {
  const create = useCreateApplication();
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { company_name: "", role: "", status: "pending", country: "", job_url: "", notes: "" },
  });

  const onSubmit = form.handleSubmit(async (values) => {
    try {
      await create.mutateAsync({
        company_name: values.company_name,
        role: values.role,
        country: values.country || null,
        job_url: values.job_url || null,
        status: values.status as FormValues["status"] & import("@/lib/types").ApplicationStatus,
        notes: values.notes || null,
        applied_at: values.applied_at || null,
      });
      toast.success("Application created");
      form.reset();
      onSuccess?.();
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  });

  return (
    <form onSubmit={onSubmit} className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="space-y-2">
          <Label htmlFor="company_name">Company</Label>
          <Input id="company_name" {...form.register("company_name")} />
        </div>
        <div className="space-y-2">
          <Label htmlFor="role">Role</Label>
          <Input id="role" {...form.register("role")} />
        </div>
        <div className="space-y-2">
          <Label htmlFor="country">Country</Label>
          <Input id="country" {...form.register("country")} />
        </div>
        <div className="space-y-2">
          <Label htmlFor="applied_at">Applied date</Label>
          <Input id="applied_at" type="date" {...form.register("applied_at")} />
        </div>
        <div className="space-y-2">
          <Label>Status</Label>
          <Select
            value={form.watch("status")}
            onValueChange={(v) => form.setValue("status", v)}
          >
            <SelectTrigger><SelectValue /></SelectTrigger>
            <SelectContent>
              {APPLICATION_STATUSES.map((s) => (
                <SelectItem key={s} value={s}>{statusLabel(s)}</SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <div className="space-y-2">
          <Label htmlFor="job_url">Job URL</Label>
          <Input id="job_url" {...form.register("job_url")} />
        </div>
      </div>
      <div className="space-y-2">
        <Label htmlFor="notes">Notes</Label>
        <Textarea id="notes" rows={3} {...form.register("notes")} />
      </div>
      <Button type="submit" disabled={create.isPending}>
        {create.isPending ? "Saving…" : "Create application"}
      </Button>
    </form>
  );
}
