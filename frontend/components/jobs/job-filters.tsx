"use client";

import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { WORK_MODES } from "@/lib/constants";
import type { JobFilters, WorkMode } from "@/lib/types";

export function JobFiltersBar({
  filters, onChange,
}: {
  filters: JobFilters;
  onChange: (next: JobFilters) => void;
}) {
  return (
    <div className="grid gap-3 rounded-xl border border-border/60 bg-card/40 p-4 sm:grid-cols-2 lg:grid-cols-5">
      <div className="space-y-1.5 lg:col-span-2">
        <Label>Search</Label>
        <Input
          placeholder="Role, company, skill…"
          value={filters.q || ""}
          onChange={(e) => onChange({ ...filters, q: e.target.value, page: 1 })}
        />
      </div>
      <div className="space-y-1.5">
        <Label>Country</Label>
        <Input
          placeholder="e.g. US"
          value={filters.country || ""}
          onChange={(e) => onChange({ ...filters, country: e.target.value, page: 1 })}
        />
      </div>
      <div className="space-y-1.5">
        <Label>Work mode</Label>
        <Select
          value={filters.work_mode || "all"}
          onValueChange={(v) =>
            onChange({ ...filters, work_mode: v === "all" ? "" : (v as WorkMode), page: 1 })
          }
        >
          <SelectTrigger><SelectValue placeholder="Any" /></SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Any</SelectItem>
            {WORK_MODES.map((m) => (
              <SelectItem key={m} value={m} className="capitalize">{m}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
      <div className="space-y-1.5">
        <Label>Min salary</Label>
        <Input
          type="number"
          placeholder="80000"
          value={filters.salary_min ?? ""}
          onChange={(e) =>
            onChange({
              ...filters,
              salary_min: e.target.value ? Number(e.target.value) : undefined,
              page: 1,
            })
          }
        />
      </div>
    </div>
  );
}
