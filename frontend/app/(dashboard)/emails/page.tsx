"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/shared/page-header";
import { EmailTimeline } from "@/components/emails/email-timeline";
import { EmailFilters } from "@/components/emails/email-filters";
import { useSyncEmails } from "@/hooks/use-emails";
import { api, getErrorMessage } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";

export default function EmailsPage() {
  const [q, setQ] = useState("");
  const [category, setCategory] = useState("");
  const [gmail, setGmail] = useState<{ connected: boolean; email?: string | null } | null>(null);
  const [connecting, setConnecting] = useState(false);
  const sync = useSyncEmails();

  useEffect(() => {
    api.emails.gmailStatus()
      .then(setGmail)
      .catch(() => setGmail({ connected: false }));
  }, []);

  const connectGmail = async () => {
    setConnecting(true);
    try {
      const { authorization_url } = await api.emails.gmailConnect();
      window.location.href = authorization_url;
    } catch (e) {
      toast.error(getErrorMessage(e));
      setConnecting(false);
    }
  };

  return (
    <div className="animate-fade-in space-y-4">
      <PageHeader
        title="Emails"
        description="Connect Google to sync application emails and keep your job pipeline updated."
        actions={
          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={connectGmail}
              disabled={connecting}
            >
              {connecting
                ? "Redirecting…"
                : gmail?.connected
                  ? `Reconnect Gmail${gmail.email ? ` (${gmail.email})` : ""}`
                  : "Connect Gmail with Google"}
            </Button>
            <Button
              onClick={() =>
                sync.mutate(undefined, {
                  onSuccess: (r) => toast.success(`Synced ${r.synced} messages`),
                  onError: (e) => toast.error(getErrorMessage(e)),
                })
              }
              disabled={sync.isPending || !gmail?.connected}
            >
              {sync.isPending ? "Syncing…" : "Sync now"}
            </Button>
          </div>
        }
      />
      {!gmail?.connected && (
        <p className="rounded-xl border border-amber-500/30 bg-amber-500/5 px-4 py-3 text-sm text-muted-foreground">
          Connect Gmail with Google to pull interview, offer, and application emails into JobFlow.
        </p>
      )}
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
