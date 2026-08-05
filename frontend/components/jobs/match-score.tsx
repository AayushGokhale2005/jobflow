"use client";

import { cn } from "@/lib/utils";

export function MatchScore({ score, size = "md" }: { score: number | null | undefined; size?: "sm" | "md" | "lg" }) {
  if (score == null) return <span className="text-muted-foreground">—</span>;
  const rounded = Math.round(score);
  const color =
    rounded >= 80 ? "text-emerald-400" : rounded >= 60 ? "text-teal-400" : rounded >= 40 ? "text-amber-400" : "text-rose-400";
  const text = size === "lg" ? "text-3xl font-bold" : size === "sm" ? "text-sm font-semibold" : "text-lg font-bold";
  return <span className={cn(text, color)}>{rounded}%</span>;
}
