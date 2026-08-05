"use client";

import { PageHeader } from "@/components/shared/page-header";
import { StatsCards } from "@/components/dashboard/stats-cards";
import { RecentApplications } from "@/components/dashboard/recent-applications";
import { UpcomingInterviews } from "@/components/dashboard/upcoming-interviews";
import { EmailActivity } from "@/components/dashboard/email-activity";
import { AnalyticsPreview } from "@/components/dashboard/analytics-preview";
import { ErrorBoundary } from "@/components/shared/error-boundary";

export default function DashboardPage() {
  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader
        title="Dashboard"
        description="Your application pipeline at a glance."
      />
      <ErrorBoundary>
        <StatsCards />
      </ErrorBoundary>
      <div className="grid gap-6 lg:grid-cols-2">
        <ErrorBoundary>
          <RecentApplications />
        </ErrorBoundary>
        <ErrorBoundary>
          <UpcomingInterviews />
        </ErrorBoundary>
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <ErrorBoundary>
          <EmailActivity />
        </ErrorBoundary>
        <ErrorBoundary>
          <AnalyticsPreview />
        </ErrorBoundary>
      </div>
    </div>
  );
}
