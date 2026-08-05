"use client";

import Link from "next/link";
import { formatDistanceToNow } from "date-fns";
import { ArrowRight } from "lucide-react";
import { useRecentApplications } from "@/hooks/use-dashboard";
import { StatusBadge } from "@/components/applications/status-badge";
import { EmptyState } from "@/components/shared/empty-state";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export function RecentApplications() {
  const { data, isLoading, isError } = useRecentApplications();

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="text-base">Recent Applications</CardTitle>
        <Button variant="ghost" size="sm" asChild>
          <Link href="/applications">
            View all <ArrowRight className="ml-1 h-3 w-3" />
          </Link>
        </Button>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <LoadingBlock rows={4} />
        ) : isError ? (
          <p className="text-sm text-muted-foreground">Unable to load applications.</p>
        ) : !data?.length ? (
          <EmptyState
            title="No applications yet"
            description="Start tracking your job search by adding your first application."
            actionLabel="Add application"
            onAction={() => window.location.assign("/applications")}
          />
        ) : (
          <div className="space-y-3">
            {data.map((app) => (
              <Link
                key={app.id}
                href="/applications"
                className="flex items-center justify-between rounded-lg border border-border/50 px-3 py-2.5 transition-colors hover:bg-accent/50"
              >
                <div className="min-w-0">
                  <p className="truncate font-medium">{app.role}</p>
                  <p className="truncate text-sm text-muted-foreground">{app.company_name}</p>
                </div>
                <div className="flex shrink-0 flex-col items-end gap-1">
                  <StatusBadge status={app.status} />
                  <span className="text-xs text-muted-foreground">
                    {formatDistanceToNow(new Date(app.updated_at), { addSuffix: true })}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
