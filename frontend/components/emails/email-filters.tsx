"use client";

import { Input } from "@/components/ui/input";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { EMAIL_CATEGORIES } from "@/lib/constants";

export function EmailFilters({
  q, category, onChange,
}: {
  q: string;
  category: string;
  onChange: (next: { q: string; category: string }) => void;
}) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row">
      <Input
        placeholder="Search emails…"
        value={q}
        onChange={(e) => onChange({ q: e.target.value, category })}
        className="sm:max-w-sm"
      />
      <Select
        value={category || "all"}
        onValueChange={(v) => onChange({ q, category: v === "all" ? "" : v })}
      >
        <SelectTrigger className="sm:w-48"><SelectValue placeholder="Category" /></SelectTrigger>
        <SelectContent>
          <SelectItem value="all">All categories</SelectItem>
          {EMAIL_CATEGORIES.map((c) => (
            <SelectItem key={c} value={c} className="capitalize">{c}</SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
