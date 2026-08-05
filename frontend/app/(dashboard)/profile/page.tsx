"use client";

import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { PageHeader } from "@/components/shared/page-header";
import { useProfile, useUpdateProfile } from "@/hooks/use-profile";
import { WORK_MODES } from "@/lib/constants";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Switch } from "@/components/ui/switch";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { toast } from "sonner";
import { getErrorMessage } from "@/lib/api";
import type { WorkMode } from "@/lib/types";

const schema = z.object({
  preferred_role: z.string().optional(),
  preferred_countries: z.string().optional(),
  preferred_cities: z.string().optional(),
  expected_salary_min: z.coerce.number().optional().nullable(),
  expected_salary_max: z.coerce.number().optional().nullable(),
  years_of_experience: z.coerce.number().optional().nullable(),
  visa_sponsorship_required: z.boolean(),
  linkedin_url: z.string().optional(),
  github_url: z.string().optional(),
  portfolio_url: z.string().optional(),
  bio: z.string().optional(),
  skills: z.string().optional(),
  work_remote: z.boolean(),
  work_hybrid: z.boolean(),
  work_onsite: z.boolean(),
});

type FormValues = z.infer<typeof schema>;

export default function ProfilePage() {
  const { data, isLoading } = useProfile();
  const update = useUpdateProfile();
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      preferred_role: "",
      preferred_countries: "",
      preferred_cities: "",
      visa_sponsorship_required: false,
      work_remote: true,
      work_hybrid: true,
      work_onsite: false,
      linkedin_url: "",
      github_url: "",
      portfolio_url: "",
      bio: "",
      skills: "",
    },
  });

  useEffect(() => {
    if (!data) return;
    form.reset({
      preferred_role: data.preferred_role || "",
      preferred_countries: (data.preferred_countries || []).join(", "),
      preferred_cities: (data.preferred_cities || []).join(", "),
      expected_salary_min: data.expected_salary_min,
      expected_salary_max: data.expected_salary_max,
      years_of_experience: data.years_of_experience,
      visa_sponsorship_required: data.visa_sponsorship_required,
      linkedin_url: data.linkedin_url || "",
      github_url: data.github_url || "",
      portfolio_url: data.portfolio_url || "",
      bio: data.bio || "",
      skills: (data.skills || []).join(", "),
      work_remote: data.work_modes?.includes("remote") ?? false,
      work_hybrid: data.work_modes?.includes("hybrid") ?? false,
      work_onsite: data.work_modes?.includes("onsite") ?? false,
    });
  }, [data, form]);

  const onSubmit = form.handleSubmit(async (values) => {
    const work_modes = (
      [
        values.work_remote && "remote",
        values.work_hybrid && "hybrid",
        values.work_onsite && "onsite",
      ].filter(Boolean) as WorkMode[]
    );
    try {
      await update.mutateAsync({
        preferred_role: values.preferred_role || null,
        preferred_countries: values.preferred_countries
          ? values.preferred_countries.split(",").map((s) => s.trim()).filter(Boolean)
          : [],
        preferred_cities: values.preferred_cities
          ? values.preferred_cities.split(",").map((s) => s.trim()).filter(Boolean)
          : [],
        expected_salary_min: values.expected_salary_min ?? null,
        expected_salary_max: values.expected_salary_max ?? null,
        years_of_experience: values.years_of_experience ?? null,
        visa_sponsorship_required: values.visa_sponsorship_required,
        linkedin_url: values.linkedin_url || null,
        github_url: values.github_url || null,
        portfolio_url: values.portfolio_url || null,
        bio: values.bio || null,
        skills: values.skills
          ? values.skills.split(",").map((s) => s.trim()).filter(Boolean)
          : [],
        work_modes,
      });
      toast.success("Profile saved");
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  });

  if (isLoading) return <LoadingBlock rows={8} />;

  return (
    <div className="animate-fade-in space-y-6">
      <PageHeader title="Profile" description="Preferences used for job matching and discovery." />
      <form onSubmit={onSubmit} className="max-w-3xl space-y-5 rounded-xl border border-border/60 bg-card/40 p-5">
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-2 sm:col-span-2">
            <Label>Preferred role</Label>
            <Input {...form.register("preferred_role")} placeholder="Senior Backend Engineer" />
          </div>
          <div className="space-y-2">
            <Label>Preferred countries</Label>
            <Input {...form.register("preferred_countries")} placeholder="US, CA, DE" />
          </div>
          <div className="space-y-2">
            <Label>Preferred cities</Label>
            <Input {...form.register("preferred_cities")} placeholder="Remote, Berlin" />
          </div>
          <div className="space-y-2">
            <Label>Salary min</Label>
            <Input type="number" {...form.register("expected_salary_min")} />
          </div>
          <div className="space-y-2">
            <Label>Salary max</Label>
            <Input type="number" {...form.register("expected_salary_max")} />
          </div>
          <div className="space-y-2">
            <Label>Years of experience</Label>
            <Input type="number" step="0.5" {...form.register("years_of_experience")} />
          </div>
          <div className="flex items-center justify-between rounded-lg border border-border/50 px-3 py-2">
            <Label>Visa sponsorship required</Label>
            <Switch
              checked={form.watch("visa_sponsorship_required")}
              onCheckedChange={(v) => form.setValue("visa_sponsorship_required", v)}
            />
          </div>
        </div>
        <div className="flex flex-wrap gap-4">
          {WORK_MODES.map((mode) => {
            const key = `work_${mode}` as "work_remote" | "work_hybrid" | "work_onsite";
            return (
              <label key={mode} className="flex items-center gap-2 text-sm capitalize">
                <Switch checked={form.watch(key)} onCheckedChange={(v) => form.setValue(key, v)} />
                {mode}
              </label>
            );
          })}
        </div>
        <div className="grid gap-4 sm:grid-cols-3">
          <div className="space-y-2"><Label>LinkedIn</Label><Input {...form.register("linkedin_url")} /></div>
          <div className="space-y-2"><Label>GitHub</Label><Input {...form.register("github_url")} /></div>
          <div className="space-y-2"><Label>Portfolio</Label><Input {...form.register("portfolio_url")} /></div>
        </div>
        <div className="space-y-2">
          <Label>Skills (comma-separated)</Label>
          <Input {...form.register("skills")} />
        </div>
        <div className="space-y-2">
          <Label>Bio</Label>
          <Textarea rows={4} {...form.register("bio")} />
        </div>
        <Button type="submit" disabled={update.isPending}>
          {update.isPending ? "Saving…" : "Save profile"}
        </Button>
      </form>
    </div>
  );
}
