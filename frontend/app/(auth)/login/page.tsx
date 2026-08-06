"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { api, getErrorMessage } from "@/lib/api";
import { useAuth } from "@/hooks/use-auth";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { toast } from "sonner";

const schema = z.object({
  email: z.string().email(),
  password: z.string().min(6),
});

type FormValues = z.infer<typeof schema>;

function LoginForm() {
  const router = useRouter();
  const params = useSearchParams();
  const next = params.get("next") || "/dashboard";
  const { refreshUser } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [providers, setProviders] = useState<{
    google: boolean;
    github: boolean;
    workos?: boolean;
  } | null>(null);
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { email: "", password: "" },
  });

  useEffect(() => {
    api.auth.providers()
      .then(setProviders)
      .catch(() => setProviders({ google: false, github: false }));
  }, []);

  const onSubmit = form.handleSubmit(async (values) => {
    try {
      if (mode === "login") await api.auth.login(values);
      else await api.auth.register({ ...values, full_name: values.email.split("@")[0] });
      await refreshUser();
      toast.success(mode === "login" ? "Welcome back" : "Account created");
      router.replace(next);
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  });

  return (
    <div className="relative flex min-h-screen items-center justify-center bg-atmosphere px-4">
      <div className="pointer-events-none absolute inset-0 bg-hero-glow" />
      <div className="relative z-10 w-full max-w-md rounded-2xl border border-border/60 bg-card/70 p-8 backdrop-blur-md animate-fade-in">
        <Link href="/" className="font-serif text-3xl tracking-tight">
          Job<span className="text-teal-400">Flow</span>
        </Link>
        <p className="mt-2 text-sm text-muted-foreground">
          Sign in to manage your job search OS.
        </p>

        <div className="mt-6 grid gap-3">
          {providers?.google !== false && (
            <Button asChild className="w-full" disabled={providers === null}>
              <a href={api.auth.googleUrl()}>Continue with Google</a>
            </Button>
          )}
          {providers && !providers.google && (
            <p className="rounded-lg border border-amber-500/30 bg-amber-500/5 px-3 py-2 text-xs text-muted-foreground">
              Google login is not configured yet. Add WorkOS credentials (preferred) or Google OAuth.
            </p>
          )}
          {providers?.workos && (
            <p className="text-xs text-muted-foreground">
              Sign-in is powered by WorkOS SSO.
            </p>
          )}
          {providers?.github && (
            <Button asChild variant="outline" className="w-full">
              <a href={api.auth.githubUrl()}>Continue with GitHub</a>
            </Button>
          )}
        </div>

        <div className="my-6 flex items-center gap-3 text-xs text-muted-foreground">
          <div className="h-px flex-1 bg-border" />
          or email
          <div className="h-px flex-1 bg-border" />
        </div>

        <form onSubmit={onSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="email">Email</Label>
            <Input id="email" type="email" {...form.register("email")} />
          </div>
          <div className="space-y-2">
            <Label htmlFor="password">Password</Label>
            <Input id="password" type="password" {...form.register("password")} />
          </div>
          <Button type="submit" className="w-full" variant="outline" disabled={form.formState.isSubmitting}>
            {mode === "login" ? "Sign in" : "Create account"}
          </Button>
        </form>

        <button
          type="button"
          className="mt-4 text-sm text-teal-400 hover:underline"
          onClick={() => setMode((m) => (m === "login" ? "register" : "login"))}
        >
          {mode === "login" ? "Need an account? Register" : "Have an account? Sign in"}
        </button>
      </div>
    </div>
  );
}

export default function LoginPage() {
  return (
    <Suspense fallback={<div className="flex min-h-screen items-center justify-center">Loading…</div>}>
      <LoginForm />
    </Suspense>
  );
}
