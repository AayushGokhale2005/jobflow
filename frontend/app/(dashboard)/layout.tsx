"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { useAuth } from "@/hooks/use-auth";
import { LoadingPage } from "@/components/shared/loading-page";

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { isAuthenticated, isLoading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.replace("/login?next=/dashboard");
    }
  }, [isAuthenticated, isLoading, router]);

  if (isLoading) return <LoadingPage />;
  if (!isAuthenticated) return <LoadingPage />;

  return <AppShell>{children}</AppShell>;
}
