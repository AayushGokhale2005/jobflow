"use client";

import Link from "next/link";
import {
  Bar,
  BarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useAnalyticsOverview } from "@/hooks/use-analytics";
import { LoadingBlock } from "@/components/shared/page-helpers";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ArrowRight } from "lucide-react";

export function AnalyticsPreview() {
  const { data, isLoading, isError } = useAnalyticsOverview();

  const chartData =
    data?.applications_over_time?.slice(-7).map((d) => ({
      date: new Date(d.date).toLocaleDateString("en-US", { weekday: "short" }),
      count: d.count,
    })) ?? [];

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="text-base">Applications This Week</CardTitle>
        <Button variant="ghost" size="sm" asChild>
          <Link href="/analytics">
            Full analytics <ArrowRight className="ml-1 h-3 w-3" />
          </Link>
        </Button>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <LoadingBlock rows={1} className="h-48" />
        ) : isError || !chartData.length ? (
          <div className="flex h-48 items-center justify-center text-sm text-muted-foreground">
            {isError ? "Unable to load analytics." : "No application data yet."}
          </div>
        ) : (
          <div className="h-48">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <XAxis
                  dataKey="date"
                  tick={{ fill: "hsl(var(--muted-foreground))", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  tick={{ fill: "hsl(var(--muted-foreground))", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                  allowDecimals={false}
                />
                <Tooltip
                  contentStyle={{
                    background: "hsl(var(--popover))",
                    border: "1px solid hsl(var(--border))",
                    borderRadius: "8px",
                  }}
                />
                <Bar dataKey="count" fill="#14B8A6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
