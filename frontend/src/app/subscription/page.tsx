"use client";

import { useEffect, useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import { api, apiErrorMessage } from "@/lib/api";
import type { Plan, Subscription } from "@/types";

function SubscriptionContent() {
  const [plans, setPlans] = useState<Plan[]>([]);
  const [subscriptions, setSubscriptions] = useState<Subscription[]>([]);
  const [loading, setLoading] = useState(true);
  const [payingPlanId, setPayingPlanId] = useState<number | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api.get("/subscriptions/plans/"), api.get("/subscriptions/mine/")])
      .then(([plansRes, subsRes]) => {
        setPlans(plansRes.data.results ?? plansRes.data);
        setSubscriptions(subsRes.data.results ?? subsRes.data);
      })
      .finally(() => setLoading(false));
  }, []);

  const activeSub = subscriptions.find((s) => s.is_active);

  const handleSubscribe = async (planId: number) => {
    setError("");
    setPayingPlanId(planId);
    try {
      const { data } = await api.post("/subscriptions/payments/initialize/", { plan_id: planId });
      // eslint-disable-next-line react-hooks/immutability -- intentional redirect to Paystack checkout from a click handler
      window.location.href = data.authorization_url;
    } catch (err) {
      setError(apiErrorMessage(err));
      setPayingPlanId(null);
    }
  };

  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">Subscription</h1>
      <p className="mt-1 text-sm text-slate-500">
        Pay monthly by card, bank transfer, or USSD via Paystack. Cancel anytime.
      </p>

      {activeSub && (
        <div className="mt-4 rounded-lg border border-green-200 bg-green-50 p-4 text-sm text-green-800">
          Active: <strong>{activeSub.plan.name}</strong> until{" "}
          {new Date(activeSub.end_date).toLocaleDateString()}
        </div>
      )}

      {error && <p className="mt-4 text-sm text-red-600">{error}</p>}

      {loading ? (
        <p className="mt-6 text-sm text-slate-500">Loading plans...</p>
      ) : (
        <div className="mt-6 grid gap-4 sm:grid-cols-2">
          {plans.map((plan) => (
            <div key={plan.id} className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
              <h3 className="font-semibold text-slate-900">{plan.name}</h3>
              <p className="mt-1 text-3xl font-bold text-blue-700">
                ₦{Number(plan.price_naira).toLocaleString()}
                <span className="text-sm font-normal text-slate-500">/{plan.duration_days} days</span>
              </p>
              {plan.description && <p className="mt-2 text-sm text-slate-500">{plan.description}</p>}
              <button
                onClick={() => handleSubscribe(plan.id)}
                disabled={payingPlanId === plan.id}
                className="mt-4 w-full rounded-md bg-blue-700 px-4 py-2 font-semibold text-white hover:bg-blue-800 disabled:opacity-60"
              >
                {payingPlanId === plan.id ? "Redirecting to Paystack..." : "Subscribe"}
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function SubscriptionPage() {
  return (
    <AuthGuard>
      <SubscriptionContent />
    </AuthGuard>
  );
}
