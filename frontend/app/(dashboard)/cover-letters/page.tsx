"use client";

import { useState } from "react";
import Link from "next/link";
import { PageHeader } from "@/components/shared/page-header";
import { CoverLetterGeneratorForm } from "@/components/cover-letters/generator-form";
import { CoverLetterPreview } from "@/components/cover-letters/preview";
import { useCoverLetters } from "@/hooks/use-cover-letters";
import { useSettings } from "@/hooks/use-settings";
import type { CoverLetter } from "@/lib/types";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { Button } from "@/components/ui/button";

export default function CoverLettersPage() {
  const { data, isLoading } = useCoverLetters({ page: 1, page_size: 20 });
  const { data: settings } = useSettings();
  const [active, setActive] = useState<CoverLetter | null>(null);

  const letter = active || data?.items?.[0] || null;
  const needsKey = settings && !settings.has_ollama_api_key;

  return (
    <div className="animate-fade-in space-y-6">
      <PageHeader
        title="Cover Letters"
        description="Generate concise Markdown cover letters with Ollama Cloud, preview, and download PDF."
      />
      {needsKey && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-amber-500/30 bg-amber-500/5 px-4 py-3 text-sm">
          <p className="text-muted-foreground">
            Paste your Ollama Cloud API key in Settings — no local install or hosting needed.
          </p>
          <Button asChild size="sm" variant="outline">
            <Link href="/settings">Open Settings</Link>
          </Button>
        </div>
      )}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-border/60 bg-card/40 p-5">
          <CoverLetterGeneratorForm onGenerated={setActive} />
        </div>
        <div>
          {isLoading && !letter ? (
            <LoadingBlock rows={6} />
          ) : letter ? (
            <CoverLetterPreview letter={letter} />
          ) : (
            <p className="text-sm text-muted-foreground">Generate a letter to preview it here.</p>
          )}
        </div>
      </div>
      {!!data?.items?.length && (
        <div className="space-y-2">
          <h3 className="text-sm font-medium text-muted-foreground">Recent</h3>
          <ul className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {data.items.map((item) => (
              <li key={item.id}>
                <button
                  type="button"
                  onClick={() => setActive(item)}
                  className="w-full rounded-lg border border-border/60 bg-card/40 px-3 py-2 text-left text-sm hover:border-teal-500/40"
                >
                  <span className="font-medium">{item.company}</span>
                  <span className="block text-xs text-muted-foreground">{item.role}</span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
