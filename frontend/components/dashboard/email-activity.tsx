"use client";

import Link from "next/link";
import { formatDistanceToNow } from "date-fns";
import { Mail } from "lucide-react";
import { useEmailActivity } from "@/hooks/use-dashboard";
import { EMAIL_CATEGORY_COLORS } from "@/lib/constants";
import type { EmailCategory } from "@/lib/types";
import { cn } from "@/lib/utils";
import { EmptyState } from "@/components/shared/empty-state";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function EmailActivity() {
  const { data, isLoading, isError } = useEmailActivity();

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <Mail className="h-4 w-4 text-sky-400" />
          Email Activity
        </CardTitle>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <LoadingBlock rows={4} />
        ) : isError ? (
          <p className="text-sm text-muted-foreground">Unable to load emails.</p>
        ) : !data?.length ? (
          <EmptyState
            title="No email activity"
            description="Connect Gmail in settings to sync recruiter emails."
            actionLabel="Go to settings"
            onAction={() => window.location.assign("/settings")}
          />
        ) : (
          <div className="space-y-3">
            {data.map((email) => (
              <Link
                key={email.id}
                href="/emails"
                className="block rounded-lg border border-border/50 px-3 py-2.5 transition-colors hover:bg-accent/50"
              >
                <div className="flex items-start justify-between gap-2">
                  <p className="line-clamp-1 font-medium">{email.subject}</p>
                  <Badge
                    variant="outline"
                    className={cn(
                      "shrink-0 border-0 text-[10px]",
                      EMAIL_CATEGORY_COLORS[email.category as EmailCategory]
                    )}
                  >
                    {email.category}
                  </Badge>
                </div>
                <p className="mt-0.5 line-clamp-1 text-sm text-muted-foreground">
                  {email.sender}
                </p>
                <p className="mt-1 text-xs text-muted-foreground">
                  {formatDistanceToNow(new Date(email.received_at), { addSuffix: true })}
                </p>
              </Link>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
