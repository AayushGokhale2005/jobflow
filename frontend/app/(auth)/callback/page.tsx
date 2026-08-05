"use client";

import { Suspense, useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { setTokens } from "@/lib/api";
import { useAuth } from "@/hooks/use-auth";
import { LoadingPage } from "@/components/shared/loading-page";
import { toast } from "sonner";

function CallbackInner() {
  const params = useSearchParams();
  const router = useRouter();
  const { refreshUser } = useAuth();

  useEffect(() => {
    const access = params.get("access_token");
    const refresh = params.get("refresh_token");
    const next = params.get("next") || "/dashboard";
    const error = params.get("error");

    (async () => {
      if (error) {
        toast.error(error);
        router.replace("/login");
        return;
      }
      if (!access || !refresh) {
        toast.error("Missing auth tokens");
        router.replace("/login");
        return;
      }
      setTokens(access, refresh);
      await refreshUser();
      toast.success("Signed in");
      router.replace(next);
    })();
  }, [params, refreshUser, router]);

  return <LoadingPage />;
}

export default function AuthCallbackPage() {
  return (
    <Suspense fallback={<LoadingPage />}>
      <CallbackInner />
    </Suspense>
  );
}
