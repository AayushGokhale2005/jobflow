"use client";

import { Badge } from "@/components/ui/badge";
import { STATUS_COLORS } from "@/lib/constants";
import { cn, statusLabel } from "@/lib/utils";
import type { ApplicationStatus } from "@/lib/types";

export function StatusBadge({ status }: { status: ApplicationStatus }) {
  return (
    <Badge variant="outline" className={cn("border capitalize", STATUS_COLORS[status])}>
      {statusLabel(status)}
    </Badge>
  );
}
