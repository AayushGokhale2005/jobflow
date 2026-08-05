"use client";

import Link from "next/link";
import { Calendar } from "lucide-react";
import { useUpcomingInterviews } from "@/hooks/use-dashboard";
import { EmptyState } from "@/components/shared/empty-state";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function UpcomingInterviews() {
  const { data, isLoading, isError } = useUpcomingInterviews();

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <Calendar className="h-4 w-4 text-teal-400" />
          Upcoming Interviews
        </CardTitle>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <LoadingBlock rows={3} />
        ) : isError ? (
          <p className="text-sm text-muted-foreground">Unable to load interviews.</p>
        ) : !data?.length ? (
          <EmptyState
            title="No upcoming interviews"
            description="Interview invitations will appear here when scheduled."
          />
        ) : (
          <div className="space-y-3">
            {data.map((app) => (
              <Link
                key={app.id}
                href="/applications"
                className="block rounded-lg border border-border/50 px-3 py-2.5 transition-colors hover:bg-accent/50"
              >
                <p className="font-medium">{app.role}</p>
                <p className="text-sm text-muted-foreground">{app.company_name}</p>
                {app.country ? (
                  <p className="mt-1 text-xs text-teal-400">{app.country}</p>
                ) : null}
              </Link>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
