import { Loader2 } from "lucide-react";
import { cn, statusLabel } from "@/lib/utils";
import { STATUS_COLORS } from "@/lib/constants";
import type { ApplicationStatus } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";

export function StatusBadge({ status }: { status: ApplicationStatus | string }) {
  const key = status as ApplicationStatus;
  return (
    <Badge
      variant="outline"
      className={cn("border font-medium", STATUS_COLORS[key] || STATUS_COLORS.pending)}
    >
      {statusLabel(status)}
    </Badge>
  );
}

export function MatchScore({ score }: { score?: number | null }) {
  if (score == null) {
    return <span className="text-xs text-muted-foreground">No score</span>;
  }
  const color =
    score >= 80
      ? "text-teal-300"
      : score >= 60
        ? "text-sky-300"
        : score >= 40
          ? "text-amber-300"
          : "text-rose-300";
  return (
    <span className={cn("font-semibold tabular-nums", color)}>{Math.round(score)}%</span>
  );
}

export function LoadingBlock({ rows = 4, className }: { rows?: number; className?: string }) {
  return (
    <div className={cn("space-y-3", className)}>
      {Array.from({ length: rows }).map((_, i) => (
        <Skeleton key={i} className="h-12 w-full" />
      ))}
    </div>
  );
}

export function InlineSpinner({ label = "Loading…" }: { label?: string }) {
  return (
    <div className="flex items-center justify-center gap-2 py-10 text-sm text-muted-foreground">
      <Loader2 className="h-4 w-4 animate-spin text-teal-400" />
      {label}
    </div>
  );
}

export function QueryError({
  message,
  onRetry,
}: {
  message?: string;
  onRetry?: () => void;
}) {
  return (
    <div className="rounded-xl border border-rose-500/30 bg-rose-500/5 px-4 py-6 text-center">
      <p className="text-sm text-rose-300">{message || "Failed to load data."}</p>
      {onRetry ? (
        <button
          type="button"
          onClick={onRetry}
          className="mt-3 text-sm font-medium text-teal-400 hover:underline"
        >
          Retry
        </button>
      ) : null}
    </div>
  );
}
