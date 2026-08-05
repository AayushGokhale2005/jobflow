"use client";

import Link from "next/link";
import { format } from "date-fns";
import { useApplications } from "@/hooks/use-applications";
import { StatusBadge } from "./status-badge";
import { EmptyState } from "@/components/shared/empty-state";
import { LoadingBlock } from "@/components/shared/page-helpers";
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";

export function ApplicationsTable({
  status, q,
}: { status?: string; q?: string }) {
  const { data, isLoading, isError } = useApplications({
    status, q, page: 1, page_size: 50, sort: "-updated_at",
  });

  if (isLoading) return <LoadingBlock rows={6} />;
  if (isError) return <p className="text-sm text-muted-foreground">Failed to load applications.</p>;
  if (!data?.items.length) {
    return (
      <EmptyState
        title="No applications"
        description="Track roles you apply to and keep status updates in one place."
      />
    );
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-border/60">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Company</TableHead>
            <TableHead>Role</TableHead>
            <TableHead>Status</TableHead>
            <TableHead>Country</TableHead>
            <TableHead>Applied</TableHead>
            <TableHead>Match</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {data.items.map((app) => (
            <TableRow key={app.id}>
              <TableCell>
                <Link href={`/applications/${app.id}`} className="font-medium hover:text-teal-400">
                  {app.company_name}
                </Link>
              </TableCell>
              <TableCell>{app.role}</TableCell>
              <TableCell><StatusBadge status={app.status} /></TableCell>
              <TableCell>{app.country || "—"}</TableCell>
              <TableCell>
                {app.applied_at ? format(new Date(app.applied_at), "MMM d, yyyy") : "—"}
              </TableCell>
              <TableCell>
                {app.match_score != null ? `${Math.round(app.match_score)}%` : "—"}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}
