"use client";

import { formatDistanceToNow } from "date-fns";
import { useEmails } from "@/hooks/use-emails";
import { EMAIL_CATEGORY_COLORS } from "@/lib/constants";
import { cn } from "@/lib/utils";
import { EmptyState } from "@/components/shared/empty-state";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { Badge } from "@/components/ui/badge";

export function EmailTimeline({
  q, category,
}: { q?: string; category?: string }) {
  const { data, isLoading, isError } = useEmails({ q, category, page: 1, page_size: 40 });

  if (isLoading) return <LoadingBlock rows={6} />;
  if (isError) return <p className="text-sm text-muted-foreground">Failed to load emails.</p>;
  if (!data?.items.length) {
    return (
      <EmptyState
        title="No email activity"
        description="Connect Gmail to sync application confirmations, interviews, and offers."
      />
    );
  }

  return (
    <ol className="space-y-3">
      {data.items.map((email) => (
        <li
          key={email.id}
          className={cn(
            "rounded-xl border border-border/60 bg-card/40 p-4",
            !email.is_read && "border-teal-500/30"
          )}
        >
          <div className="flex flex-wrap items-center gap-2">
            <Badge className={EMAIL_CATEGORY_COLORS[email.category]} variant="secondary">
              {email.category}
            </Badge>
            <span className="text-xs text-muted-foreground">
              {formatDistanceToNow(new Date(email.received_at), { addSuffix: true })}
            </span>
          </div>
          <p className="mt-2 font-medium">{email.subject}</p>
          <p className="text-sm text-muted-foreground">{email.sender}</p>
          {email.snippet && <p className="mt-2 text-sm text-muted-foreground line-clamp-2">{email.snippet}</p>}
        </li>
      ))}
    </ol>
  );
}
