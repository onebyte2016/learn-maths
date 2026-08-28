"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import { api } from "@/lib/api";
import type { Dashboard } from "@/types";

function Bar({ accuracy }: { accuracy: number }) {
  const color = accuracy >= 70 ? "bg-green-500" : accuracy >= 50 ? "bg-amber-500" : "bg-red-500";
  return (
    <div className="h-2 w-full rounded-full bg-slate-100">
      <div className={`h-2 rounded-full ${color}`} style={{ width: `${accuracy}%` }} />
    </div>
  );
}

function DashboardContent() {
  const [data, setData] = useState<Dashboard | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/progress/dashboard/")
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p className="mx-auto max-w-4xl px-4 py-10 text-sm text-slate-500">Loading...</p>;
  if (!data) return null;

  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">My Progress</h1>

      <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-2">
        <div className="rounded-lg border border-slate-200 bg-white p-5 text-center">
          <p className="text-3xl font-bold text-blue-700">{data.total_attempts}</p>
          <p className="mt-1 text-sm text-slate-500">Quizzes &amp; mocks taken</p>
        </div>
        <div className="rounded-lg border border-slate-200 bg-white p-5 text-center">
          <p className="text-3xl font-bold text-blue-700">{data.average_percentage}%</p>
          <p className="mt-1 text-sm text-slate-500">Average score</p>
        </div>
      </div>

      {data.total_attempts === 0 ? (
        <div className="mt-8 rounded-lg border border-slate-200 bg-white p-6 text-center text-sm text-slate-500">
          Take a quiz to start building your performance dashboard.{" "}
          <Link href="/quizzes" className="font-semibold text-blue-700">
            Browse quizzes →
          </Link>
        </div>
      ) : (
        <>
          <div className="mt-8 grid gap-6 sm:grid-cols-2">
            <div>
              <h2 className="font-semibold text-green-700">💪 Strengths</h2>
              <div className="mt-2 space-y-3">
                {data.strengths.length === 0 && (
                  <p className="text-sm text-slate-500">Keep practicing to build up strengths.</p>
                )}
                {data.strengths.map((t) => (
                  <div key={t.topic_id}>
                    <div className="flex justify-between text-sm">
                      <span>{t.topic_title}</span>
                      <span className="text-slate-500">{t.accuracy}%</span>
                    </div>
                    <Bar accuracy={t.accuracy} />
                  </div>
                ))}
              </div>
            </div>
            <div>
              <h2 className="font-semibold text-red-700">⚠️ Weak areas</h2>
              <div className="mt-2 space-y-3">
                {data.weak_areas.length === 0 && (
                  <p className="text-sm text-slate-500">No weak areas detected yet — nice work!</p>
                )}
                {data.weak_areas.map((t) => (
                  <div key={t.topic_id}>
                    <div className="flex justify-between text-sm">
                      <span>{t.topic_title}</span>
                      <span className="text-slate-500">{t.accuracy}%</span>
                    </div>
                    <Bar accuracy={t.accuracy} />
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="mt-8">
            <h2 className="text-lg font-semibold text-slate-900">All topics</h2>
            <div className="mt-3 space-y-3">
              {data.topic_breakdown.map((t) => (
                <div key={t.topic_id}>
                  <div className="flex justify-between text-sm">
                    <span>{t.topic_title}</span>
                    <span className="text-slate-500">
                      {t.correct}/{t.total} ({t.accuracy}%)
                    </span>
                  </div>
                  <Bar accuracy={t.accuracy} />
                </div>
              ))}
            </div>
          </div>

          <div className="mt-8">
            <h2 className="text-lg font-semibold text-slate-900">Recent attempts</h2>
            <ul className="mt-3 space-y-2">
              {data.recent_attempts.map((a) => (
                <li key={a.id} className="flex justify-between rounded-lg border border-slate-200 bg-white p-3 text-sm">
                  <Link href={`/quizzes/attempts/${a.id}`} className="font-medium text-blue-700">
                    {a.quiz.title}
                  </Link>
                  <span className="text-slate-500">{a.percentage}%</span>
                </li>
              ))}
            </ul>
          </div>
        </>
      )}
    </div>
  );
}

export default function ProgressPage() {
  return (
    <AuthGuard allowRoles={["student"]}>
      <DashboardContent />
    </AuthGuard>
  );
}
