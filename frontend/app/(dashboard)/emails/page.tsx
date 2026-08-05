"use client";

import { useState } from "react";
import { PageHeader } from "@/components/shared/page-header";
import { EmailTimeline } from "@/components/emails/email-timeline";
import { EmailFilters } from "@/components/emails/email-filters";
import { useSyncEmails } from "@/hooks/use-emails";
import { api } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";
import { getErrorMessage } from "@/lib/api";

export default function EmailsPage() {
  const [q, setQ] = useState("");
  const [category, setCategory] = useState("");
  const sync = useSyncEmails();

  return (
    <div className="animate-fade-in space-y-4">
      <PageHeader
        title="Emails"
        description="Searchable timeline of application-related Gmail messages."
        actions={
          <div className="flex gap-2">
            <Button asChild variant="outline">
              <a href={api.emails.gmailConnectUrl()}>Connect Gmail</a>
            </Button>
            <Button
              onClick={() =>
                sync.mutate(undefined, {
                  onSuccess: (r) => toast.success(`Synced ${r.synced} messages`),
                  onError: (e) => toast.error(getErrorMessage(e)),
                })
              }
              disabled={sync.isPending}
            >
              {sync.isPending ? "Syncing…" : "Sync now"}
            </Button>
          </div>
        }
      />
      <EmailFilters
        q={q}
        category={category}
        onChange={({ q: nq, category: nc }) => {
          setQ(nq);
          setCategory(nc);
        }}
      />
      <EmailTimeline q={q || undefined} category={category || undefined} />
    </div>
  );
}
