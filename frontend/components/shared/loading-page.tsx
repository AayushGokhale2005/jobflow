import { Loader2 } from "lucide-react";

export function LoadingPage({ label = "Loading…" }: { label?: string }) {
  return (
    <div className="flex min-h-[50vh] flex-col items-center justify-center gap-3">
      <Loader2 className="h-8 w-8 animate-spin text-teal-400" />
      <p className="text-sm text-muted-foreground">{label}</p>
    </div>
  );
}
