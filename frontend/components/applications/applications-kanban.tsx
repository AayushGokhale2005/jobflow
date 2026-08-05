"use client";

import { useMemo } from "react";
import Link from "next/link";
import { useApplications, useUpdateApplication } from "@/hooks/use-applications";
import { KANBAN_COLUMNS } from "@/lib/constants";
import { statusLabel } from "@/lib/utils";
import type { ApplicationStatus } from "@/lib/types";
import { StatusBadge } from "./status-badge";
import { EmptyState } from "@/components/shared/empty-state";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";

export function ApplicationsKanban() {
  const { data, isLoading } = useApplications({ page: 1, page_size: 200 });
  const update = useUpdateApplication();

  const columns = useMemo(() => {
    const map: Record<string, typeof data extends undefined ? never[] : NonNullable<typeof data>["items"]> = {};
    for (const col of KANBAN_COLUMNS) map[col] = [];
    for (const app of data?.items ?? []) {
      if (map[app.status]) map[app.status].push(app);
      else if (map.pending) map.pending.push(app);
    }
    return map;
  }, [data]);

  if (isLoading) return <LoadingBlock rows={8} />;
  if (!data?.items.length) {
    return <EmptyState title="No applications" description="Add an application to use the board." />;
  }

  return (
    <div className="flex gap-4 overflow-x-auto pb-4">
      {KANBAN_COLUMNS.map((col) => (
        <div key={col} className="w-72 shrink-0 rounded-xl border border-border/60 bg-card/40 p-3">
          <div className="mb-3 flex items-center justify-between">
            <h3 className="text-sm font-medium">{statusLabel(col)}</h3>
            <span className="text-xs text-muted-foreground">{columns[col]?.length ?? 0}</span>
          </div>
          <div className="space-y-2">
            {(columns[col] ?? []).map((app) => (
              <div key={app.id} className="rounded-lg border border-border/50 bg-background/60 p-3">
                <Link href={`/applications/${app.id}`} className="font-medium hover:text-teal-400">
                  {app.company_name}
                </Link>
                <p className="mt-0.5 text-xs text-muted-foreground">{app.role}</p>
                <div className="mt-2 flex flex-wrap gap-1">
                  {KANBAN_COLUMNS.filter((c) => c !== app.status).slice(0, 3).map((next) => (
                    <Button
                      key={next}
                      size="sm"
                      variant="ghost"
                      className="h-6 px-1.5 text-[10px]"
                      onClick={() =>
                        update.mutate(
                          { id: app.id, payload: { status: next as ApplicationStatus } },
                          { onSuccess: () => toast.success(`Moved to ${statusLabel(next)}`) }
                        )
                      }
                    >
                      → {statusLabel(next).split(" ")[0]}
                    </Button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
