"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import { api } from "@/lib/api";
import { useAuthStore } from "@/lib/authStore";
import type { LiveClass, Subscription } from "@/types";

function DashboardContent() {
  const user = useAuthStore((s) => s.user);
  const [subscriptions, setSubscriptions] = useState<Subscription[]>([]);
  const [upcoming, setUpcoming] = useState<LiveClass[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get("/subscriptions/mine/"),
      api.get("/live-classes/", { params: { status: "scheduled" } }),
    ])
      .then(([subsRes, liveRes]) => {
        setSubscriptions(subsRes.data.results ?? subsRes.data);
        setUpcoming((liveRes.data.results ?? liveRes.data).slice(0, 3));
      })
      .finally(() => setLoading(false));
  }, []);

  const activeSub = subscriptions.find((s) => s.is_active);

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">
        Welcome back{user?.first_name ? `, ${user.first_name}` : ""} 👋
      </h1>

      {!loading && (
        <div
          className={`mt-6 rounded-lg border p-4 ${
            activeSub ? "border-green-200 bg-green-50" : "border-amber-200 bg-amber-50"
          }`}
        >
          {activeSub ? (
            <p className="text-sm text-green-800">
              Your <strong>{activeSub.plan.name}</strong> subscription is active until{" "}
              {new Date(activeSub.end_date).toLocaleDateString()}.
            </p>
          ) : (
            <p className="text-sm text-amber-800">
              You don&apos;t have an active subscription yet.{" "}
              <Link href="/subscription" className="font-semibold underline">
                Subscribe now
              </Link>{" "}
              to unlock lessons, quizzes, and live classes.
            </p>
          )}
        </div>
      )}

      <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {[
          { href: "/curriculum", title: "Browse Lessons", body: "Class level → term → topic" },
          { href: "/quizzes", title: "Quizzes & Mock Exams", body: "Topic quizzes + timed mocks" },
          { href: "/live-classes", title: "Live Classes", body: "Join or watch replays" },
          { href: "/progress", title: "My Progress", body: "Strengths & weak areas" },
        ].map((c) => (
          <Link
            key={c.href}
            href={c.href}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm hover:border-blue-300 hover:shadow"
          >
            <h3 className="font-semibold text-slate-900">{c.title}</h3>
            <p className="mt-1 text-sm text-slate-500">{c.body}</p>
          </Link>
        ))}
      </div>

      <div className="mt-10">
        <h2 className="text-lg font-semibold text-slate-900">Upcoming live classes</h2>
        {upcoming.length === 0 ? (
          <p className="mt-2 text-sm text-slate-500">No live classes scheduled yet.</p>
        ) : (
          <ul className="mt-3 space-y-2">
            {upcoming.map((lc) => (
              <li key={lc.id} className="rounded-lg border border-slate-200 bg-white p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-slate-900">{lc.title}</p>
                    <p className="text-sm text-slate-500">
                      {new Date(lc.scheduled_start).toLocaleString()}
                    </p>
                  </div>
                  <Link href={`/live-classes/${lc.id}`} className="text-sm font-medium text-blue-700">
                    View →
                  </Link>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

export default function DashboardPage() {
  return (
    <AuthGuard>
      <DashboardContent />
    </AuthGuard>
  );
}
