"use client";

import { useEffect, useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import { api, apiErrorMessage } from "@/lib/api";
import type { Dashboard, ParentChildLink } from "@/types";

function Bar({ accuracy }: { accuracy: number }) {
  const color = accuracy >= 70 ? "bg-green-500" : accuracy >= 50 ? "bg-amber-500" : "bg-red-500";
  return (
    <div className="h-2 w-full rounded-full bg-slate-100">
      <div className={`h-2 rounded-full ${color}`} style={{ width: `${accuracy}%` }} />
    </div>
  );
}

function ParentContent() {
  const [links, setLinks] = useState<ParentChildLink[]>([]);
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [selected, setSelected] = useState<number | null>(null);
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [loading, setLoading] = useState(true);

  const loadLinks = () => {
    return api.get("/auth/parent/children/").then((res) => {
      const data: ParentChildLink[] = res.data.results ?? res.data;
      setLinks(data);
      if (data.length > 0) setSelected((prev) => prev ?? data[0].student.id);
    });
  };

  useEffect(() => {
    loadLinks().finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (selected === null) return;
    api.get(`/progress/dashboard/${selected}/`).then((res) => setDashboard(res.data));
  }, [selected]);

  const handleLink = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/auth/parent/children/", { student_email: email });
      setEmail("");
      loadLinks();
    } catch (err) {
      setError(apiErrorMessage(err));
    }
  };

  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">My Children</h1>
      <p className="mt-1 text-sm text-slate-500">
        Link your child&apos;s account (by the email they registered with) to follow their progress.
      </p>

      <form onSubmit={handleLink} className="mt-4 flex gap-2">
        <input
          type="email"
          required
          placeholder="Child's registered email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="flex-1 rounded-md border border-slate-300 px-3 py-2 text-sm"
        />
        <button type="submit" className="rounded-md bg-blue-700 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800">
          Link child
        </button>
      </form>
      {error && <p className="mt-2 text-sm text-red-600">{error}</p>}

      {!loading && links.length === 0 ? (
        <p className="mt-6 text-sm text-slate-500">No children linked yet.</p>
      ) : (
        <div className="mt-6 flex gap-2">
          {links.map((l) => (
            <button
              key={l.id}
              onClick={() => setSelected(l.student.id)}
              className={`rounded-full px-4 py-1.5 text-sm font-medium ${
                selected === l.student.id ? "bg-blue-700 text-white" : "border border-slate-300 text-slate-600"
              }`}
            >
              {l.student.first_name || l.student.email}
            </button>
          ))}
        </div>
      )}

      {dashboard && (
        <div className="mt-8">
          <div className="grid grid-cols-2 gap-4">
            <div className="rounded-lg border border-slate-200 bg-white p-5 text-center">
              <p className="text-3xl font-bold text-blue-700">{dashboard.total_attempts}</p>
              <p className="mt-1 text-sm text-slate-500">Quizzes taken</p>
            </div>
            <div className="rounded-lg border border-slate-200 bg-white p-5 text-center">
              <p className="text-3xl font-bold text-blue-700">{dashboard.average_percentage}%</p>
              <p className="mt-1 text-sm text-slate-500">Average score</p>
            </div>
          </div>

          <div className="mt-6">
            <h2 className="text-lg font-semibold text-slate-900">Topic breakdown</h2>
            <div className="mt-3 space-y-3">
              {dashboard.topic_breakdown.map((t) => (
                <div key={t.topic_id}>
                  <div className="flex justify-between text-sm">
                    <span>{t.topic_title}</span>
                    <span className="text-slate-500">{t.accuracy}%</span>
                  </div>
                  <Bar accuracy={t.accuracy} />
                </div>
              ))}
              {dashboard.topic_breakdown.length === 0 && (
                <p className="text-sm text-slate-500">No quiz activity yet.</p>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default function ParentPage() {
  return (
    <AuthGuard allowRoles={["parent"]}>
      <ParentContent />
    </AuthGuard>
  );
}
