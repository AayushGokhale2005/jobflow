"use client";

import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { useTheme } from "next-themes";
import { PageHeader } from "@/components/shared/page-header";
import { useSettings, useUpdateSettings } from "@/hooks/use-settings";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { toast } from "sonner";
import { getErrorMessage } from "@/lib/api";

export default function SettingsPage() {
  const { data, isLoading } = useSettings();
  const update = useUpdateSettings();
  const { setTheme } = useTheme();
  const form = useForm({
    defaultValues: {
      ollama_api_key: "",
      default_ai_model: "llama3.1",
      resume_template: "default",
      cover_letter_template: "default",
      email_sync_frequency_minutes: 15,
      notify_new_matching_jobs: true,
      notify_interview_invitations: true,
      notify_assessment_deadlines: true,
      notify_application_reminders: true,
      notify_daily_summary: true,
      dark_mode: true,
    },
  });

  useEffect(() => {
    if (!data) return;
    form.reset({
      ollama_api_key: "",
      default_ai_model: data.default_ai_model,
      resume_template: data.resume_template,
      cover_letter_template: data.cover_letter_template,
      email_sync_frequency_minutes: data.email_sync_frequency_minutes,
      notify_new_matching_jobs: data.notify_new_matching_jobs,
      notify_interview_invitations: data.notify_interview_invitations,
      notify_assessment_deadlines: data.notify_assessment_deadlines,
      notify_application_reminders: data.notify_application_reminders,
      notify_daily_summary: data.notify_daily_summary,
      dark_mode: data.dark_mode,
    });
  }, [data, form]);

  const onSubmit = form.handleSubmit(async (values) => {
    try {
      await update.mutateAsync({
        ...values,
        ollama_api_key: values.ollama_api_key || undefined,
      });
      setTheme(values.dark_mode ? "dark" : "light");
      toast.success("Settings saved");
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  });

  if (isLoading) return <LoadingBlock rows={8} />;

  const notifKeys = [
    ["notify_new_matching_jobs", "New matching jobs"],
    ["notify_interview_invitations", "Interview invitations"],
    ["notify_assessment_deadlines", "Assessment deadlines"],
    ["notify_application_reminders", "Application reminders"],
    ["notify_daily_summary", "Daily summary"],
  ] as const;

  return (
    <div className="animate-fade-in space-y-6">
      <PageHeader title="Settings" description="AI, email sync, and notification preferences." />
      <form onSubmit={onSubmit} className="max-w-2xl space-y-5 rounded-xl border border-border/60 bg-card/40 p-5">
        <div className="space-y-2">
          <Label>Ollama Cloud API key</Label>
          <Input
            type="password"
            placeholder={data?.has_ollama_api_key ? "•••••••• (saved)" : "ollama_…"}
            {...form.register("ollama_api_key")}
          />
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-2">
            <Label>Default AI model</Label>
            <Input {...form.register("default_ai_model")} />
          </div>
          <div className="space-y-2">
            <Label>Email sync (minutes)</Label>
            <Input type="number" {...form.register("email_sync_frequency_minutes", { valueAsNumber: true })} />
          </div>
          <div className="space-y-2">
            <Label>Resume template</Label>
            <Input {...form.register("resume_template")} />
          </div>
          <div className="space-y-2">
            <Label>Cover letter template</Label>
            <Input {...form.register("cover_letter_template")} />
          </div>
        </div>
        <div className="space-y-3">
          <p className="text-sm font-medium">Notifications</p>
          {notifKeys.map(([key, label]) => (
            <div key={key} className="flex items-center justify-between">
              <Label>{label}</Label>
              <Switch
                checked={form.watch(key)}
                onCheckedChange={(v) => form.setValue(key, v)}
              />
            </div>
          ))}
        </div>
        <div className="flex items-center justify-between">
          <Label>Dark mode</Label>
          <Switch
            checked={form.watch("dark_mode")}
            onCheckedChange={(v) => form.setValue("dark_mode", v)}
          />
        </div>
        <Button type="submit" disabled={update.isPending}>
          {update.isPending ? "Saving…" : "Save settings"}
        </Button>
      </form>
    </div>
  );
}
