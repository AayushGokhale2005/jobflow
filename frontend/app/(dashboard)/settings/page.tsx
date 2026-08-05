"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { useTheme } from "next-themes";
import { CheckCircle2, ChevronDown, ExternalLink, KeyRound } from "lucide-react";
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
  const [clearKey, setClearKey] = useState(false);
  const [showMore, setShowMore] = useState(false);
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
    setClearKey(false);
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
      const keyPayload =
        clearKey && !values.ollama_api_key
          ? { ollama_api_key: null }
          : values.ollama_api_key
            ? { ollama_api_key: values.ollama_api_key }
            : {};
      await update.mutateAsync({
        ...values,
        ...keyPayload,
      });
      setTheme(values.dark_mode ? "dark" : "light");
      form.setValue("ollama_api_key", "");
      setClearKey(false);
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

  const hasKey = Boolean(data?.has_ollama_api_key) && !clearKey;

  return (
    <div className="animate-fade-in space-y-6">
      <PageHeader
        title="Settings"
        description="Paste your Ollama Cloud API key. Nothing else to host or configure for AI."
      />
      <form onSubmit={onSubmit} className="max-w-xl space-y-6">
        <section className="space-y-4 rounded-xl border border-teal-500/25 bg-gradient-to-br from-teal-500/5 to-transparent p-5">
          <div className="flex items-start gap-3">
            <div className="mt-0.5 rounded-lg bg-teal-500/15 p-2 text-teal-400">
              <KeyRound className="h-4 w-4" />
            </div>
            <div className="min-w-0 flex-1 space-y-1">
              <h2 className="text-base font-medium">Ollama Cloud API key</h2>
              <p className="text-sm text-muted-foreground">
                Paste the key and save. JobFlow uses Ollama Cloud — no local Ollama,
                no env files, no hosting setup.
              </p>
            </div>
          </div>

          {hasKey ? (
            <div className="flex flex-wrap items-center gap-2 rounded-lg border border-border/60 bg-card/50 px-3 py-2 text-sm">
              <CheckCircle2 className="h-4 w-4 text-teal-400" />
              <span>API key saved and encrypted</span>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                className="ml-auto h-7 text-muted-foreground"
                onClick={() => {
                  setClearKey(true);
                  form.setValue("ollama_api_key", "");
                }}
              >
                Replace / remove
              </Button>
            </div>
          ) : (
            <div className="space-y-2">
              <Label htmlFor="ollama_api_key">Paste API key</Label>
              <Input
                id="ollama_api_key"
                type="password"
                autoComplete="off"
                placeholder="ollama_…"
                {...form.register("ollama_api_key")}
              />
              {clearKey && data?.has_ollama_api_key && (
                <p className="text-xs text-amber-400/90">
                  Leave blank and save to remove the current key, or paste a new one.
                </p>
              )}
            </div>
          )}

          <a
            href="https://ollama.com/settings/keys"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 text-sm text-teal-400 hover:text-teal-300"
          >
            Get a key from ollama.com
            <ExternalLink className="h-3.5 w-3.5" />
          </a>

          <Button type="submit" disabled={update.isPending} className="w-full sm:w-auto">
            {update.isPending ? "Saving…" : "Save API key"}
          </Button>
        </section>

        <div className="space-y-3">
          <button
            type="button"
            onClick={() => setShowMore((v) => !v)}
            className="flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground"
          >
            <ChevronDown className={`h-4 w-4 transition ${showMore ? "rotate-180" : ""}`} />
            More preferences
          </button>

          {showMore && (
            <section className="space-y-5 rounded-xl border border-border/60 bg-card/40 p-5">
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <Label>Default AI model</Label>
                  <Input {...form.register("default_ai_model")} placeholder="llama3.1" />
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
              <Button type="submit" disabled={update.isPending} variant="secondary">
                {update.isPending ? "Saving…" : "Save preferences"}
              </Button>
            </section>
          )}
        </div>

        <Button type="button" variant="outline" asChild>
          <Link href="/cover-letters">Try cover letters</Link>
        </Button>
      </form>
    </div>
  );
}
