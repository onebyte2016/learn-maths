"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { useAuthStore } from "@/lib/authStore";
import type { Role } from "@/types";

export default function AuthGuard({
  children,
  allowRoles,
}: {
  children: React.ReactNode;
  allowRoles?: Role[];
}) {
  const { access, user, hydrated } = useAuthStore();
  const router = useRouter();

  useEffect(() => {
    if (!hydrated) return;
    if (!access) {
      router.replace("/login");
      return;
    }
    if (allowRoles && user && !allowRoles.includes(user.role)) {
      router.replace("/dashboard");
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [hydrated, access, user]);

  if (!hydrated || !access) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center text-slate-500">
        Loading...
      </div>
    );
  }

  return <>{children}</>;
}
