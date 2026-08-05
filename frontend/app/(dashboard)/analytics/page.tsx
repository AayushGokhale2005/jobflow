"use client";

import { PageHeader } from "@/components/shared/page-header";
import { AnalyticsCharts } from "@/components/analytics/analytics-charts";
import { StatsCards } from "@/components/dashboard/stats-cards";

export default function AnalyticsPage() {
  return (
    <div className="animate-fade-in space-y-6">
      <PageHeader
        title="Analytics"
        description="Interview rate, response trends, and funnel health."
      />
      <StatsCards />
      <AnalyticsCharts />
    </div>
  );
}
