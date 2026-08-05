"use client";

import {
  Briefcase,
  Calendar,
  ClipboardCheck,
  Clock,
  TrendingUp,
  XCircle,
} from "lucide-react";
import { useDashboardStats } from "@/hooks/use-dashboard";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

const statConfig = [
  { key: "total_applications", label: "Total Apps", icon: Briefcase, color: "text-teal-400" },
  { key: "applications_today", label: "Today", icon: TrendingUp, color: "text-sky-400" },
  { key: "interviews", label: "Interviews", icon: Calendar, color: "text-cyan-400" },
  { key: "online_assessments", label: "Assessments", icon: ClipboardCheck, color: "text-indigo-400" },
  { key: "rejections", label: "Rejections", icon: XCircle, color: "text-rose-400" },
  { key: "pending", label: "Pending", icon: Clock, color: "text-amber-400" },
] as const;

export function StatsCards() {
  const { data, isLoading, isError } = useDashboardStats();

  if (isLoading) {
    return (
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {Array.from({ length: 6 }).map((_, i) => (
          <Card key={i}>
            <CardHeader className="pb-2">
              <Skeleton className="h-4 w-20" />
            </CardHeader>
            <CardContent>
              <Skeleton className="h-8 w-12" />
            </CardContent>
          </Card>
        ))}
      </div>
    );
  }

  if (isError || !data) {
    return (
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {statConfig.map((stat) => (
          <Card key={stat.key}>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                {stat.label}
              </CardTitle>
              <stat.icon className={`h-4 w-4 ${stat.color}`} />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold tabular-nums">—</div>
            </CardContent>
          </Card>
        ))}
      </div>
    );
  }

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
      {statConfig.map((stat) => (
        <Card key={stat.key} className="animate-fade-in">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              {stat.label}
            </CardTitle>
            <stat.icon className={`h-4 w-4 ${stat.color}`} />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold tabular-nums">
              {data[stat.key] ?? 0}
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
