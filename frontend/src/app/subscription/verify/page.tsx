"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import { api, apiErrorMessage } from "@/lib/api";
import type { Payment } from "@/types";

function VerifyContent() {
  const searchParams = useSearchParams();
  const reference = searchParams.get("reference") || searchParams.get("trxref");
  const [payment, setPayment] = useState<Payment | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!reference) {
      // eslint-disable-next-line react-hooks/set-state-in-effect -- no async work needed, just surface the error immediately
      setError("No payment reference found.");
      setLoading(false);
      return;
    }
    api
      .get("/subscriptions/payments/verify/", { params: { reference } })
      .then((res) => setPayment(res.data))
      .catch((err) => setError(apiErrorMessage(err)))
      .finally(() => setLoading(false));
  }, [reference]);

  return (
    <div className="mx-auto max-w-md px-4 py-16 text-center">
      {loading ? (
        <p className="text-sm text-slate-500">Verifying your payment...</p>
      ) : error ? (
        <div className="rounded-lg border border-red-200 bg-red-50 p-6 text-red-800">{error}</div>
      ) : payment?.status === "success" ? (
        <div className="rounded-lg border border-green-200 bg-green-50 p-6 text-green-800">
          <p className="text-lg font-semibold">Payment successful! 🎉</p>
          <p className="mt-1 text-sm">Your subscription is now active.</p>
        </div>
      ) : (
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-6 text-amber-800">
          <p className="font-semibold">Payment not confirmed yet.</p>
          <p className="mt-1 text-sm">Status: {payment?.status}</p>
        </div>
      )}

      <Link href="/dashboard" className="mt-6 inline-block text-sm font-medium text-blue-700">
        Go to dashboard →
      </Link>
    </div>
  );
}

export default function VerifyPage() {
  return (
    <AuthGuard>
      <Suspense fallback={<p className="mx-auto max-w-md px-4 py-16 text-center text-sm text-slate-500">Loading...</p>}>
        <VerifyContent />
      </Suspense>
    </AuthGuard>
  );
}
