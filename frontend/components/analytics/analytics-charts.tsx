"use client";

import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer,
  Tooltip, XAxis, YAxis, Cell,
} from "recharts";
import { useAnalyticsOverview } from "@/hooks/use-analytics";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { EmptyState } from "@/components/shared/empty-state";
import { statusLabel } from "@/lib/utils";

const COLORS = ["#14B8A6", "#38BDF8", "#818CF8", "#F472B6", "#FBBF24", "#34D399"];

export function AnalyticsCharts() {
  const { data, isLoading, isError } = useAnalyticsOverview();

  if (isLoading) return <LoadingBlock rows={8} />;
  if (isError || !data) {
    return <EmptyState title="Analytics unavailable" description="Apply to roles to unlock insights." />;
  }

  const hasTime = data.applications_over_time?.length > 0;

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <Card>
        <CardHeader><CardTitle className="text-base">Applications over time</CardTitle></CardHeader>
        <CardContent className="h-64">
          {!hasTime ? (
            <p className="text-sm text-muted-foreground">Not enough data yet.</p>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.applications_over_time}>
                <defs>
                  <linearGradient id="appsFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#14B8A6" stopOpacity={0.4} />
                    <stop offset="100%" stopColor="#14B8A6" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} stroke="hsl(var(--muted-foreground))" />
                <YAxis tick={{ fontSize: 11 }} stroke="hsl(var(--muted-foreground))" />
                <Tooltip />
                <Area type="monotone" dataKey="count" stroke="#14B8A6" fill="url(#appsFill)" />
              </AreaChart>
            </ResponsiveContainer>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle className="text-base">Status breakdown</CardTitle></CardHeader>
        <CardContent className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={(data.status_breakdown || []).map((s) => ({ ...s, label: statusLabel(s.status) }))}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis dataKey="label" tick={{ fontSize: 10 }} stroke="hsl(var(--muted-foreground))" />
              <YAxis tick={{ fontSize: 11 }} stroke="hsl(var(--muted-foreground))" />
              <Tooltip />
              <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                {(data.status_breakdown || []).map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle className="text-base">Conversion funnel</CardTitle></CardHeader>
        <CardContent className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart layout="vertical" data={data.conversion_funnel || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis type="number" tick={{ fontSize: 11 }} stroke="hsl(var(--muted-foreground))" />
              <YAxis type="category" dataKey="stage" width={100} tick={{ fontSize: 11 }} stroke="hsl(var(--muted-foreground))" />
              <Tooltip />
              <Bar dataKey="count" fill="#38BDF8" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle className="text-base">Top companies</CardTitle></CardHeader>
        <CardContent>
          <ul className="space-y-2">
            {(data.top_companies || []).slice(0, 8).map((c) => (
              <li key={c.company} className="flex items-center justify-between text-sm">
                <span>{c.company}</span>
                <span className="tabular-nums text-muted-foreground">{c.count}</span>
              </li>
            ))}
            {!data.top_companies?.length && (
              <li className="text-sm text-muted-foreground">No company data yet.</li>
            )}
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
