"use client";

import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/hooks/use-auth";

export default function LandingPage() {
  const { isAuthenticated, isLoading } = useAuth();
  const ctaHref = isAuthenticated ? "/dashboard" : "/login";

  return (
    <div className="relative min-h-screen overflow-hidden bg-atmosphere">
      <div className="pointer-events-none absolute inset-0 bg-hero-glow" />
      <div className="pointer-events-none absolute -left-32 top-1/3 h-96 w-96 animate-float rounded-full bg-teal-500/10 blur-3xl" />
      <div className="pointer-events-none absolute -right-24 bottom-1/4 h-80 w-80 rounded-full bg-sky-500/10 blur-3xl" />

      <header className="relative z-10 mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
        <span className="font-serif text-2xl tracking-tight">
          Job<span className="text-teal-400">Flow</span>
        </span>
        <Button asChild variant="ghost" size="sm">
          <Link href={ctaHref}>{isAuthenticated ? "Dashboard" : "Sign in"}</Link>
        </Button>
      </header>

      <main className="relative z-10 mx-auto flex min-h-[calc(100vh-5rem)] max-w-6xl flex-col justify-center px-6 pb-24 pt-8">
        <p className="mb-4 font-serif text-5xl tracking-tight text-foreground sm:text-6xl md:text-7xl lg:text-8xl">
          Job<span className="text-gradient">Flow</span>
        </p>
        <h1 className="max-w-2xl text-2xl font-medium leading-snug text-foreground/90 sm:text-3xl md:text-4xl">
          Your AI-powered job search operating system
        </h1>
        <p className="mt-5 max-w-xl text-base text-muted-foreground sm:text-lg">
          Discover roles, track applications, generate cover letters, and sync
          interview emails — all in one calm, focused workspace.
        </p>
        <div className="mt-10 flex flex-wrap items-center gap-4">
          <Button asChild size="lg" className="gap-2" disabled={isLoading}>
            <Link href={ctaHref}>
              {isAuthenticated ? "Open dashboard" : "Get started"}
              <ArrowRight className="h-4 w-4" />
            </Link>
          </Button>
          {!isAuthenticated && (
            <Button asChild variant="outline" size="lg">
              <Link href="/login">Sign in with Google or GitHub</Link>
            </Button>
          )}
        </div>
      </main>
    </div>
  );
}
