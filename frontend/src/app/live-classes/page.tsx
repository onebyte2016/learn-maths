"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { LiveClass } from "@/types";

const statusStyles: Record<LiveClass["status"], string> = {
  scheduled: "bg-blue-100 text-blue-700",
  live: "bg-red-100 text-red-700",
  ended: "bg-slate-100 text-slate-600",
  cancelled: "bg-slate-100 text-slate-400 line-through",
};

export default function LiveClassesPage() {
  const [classes, setClasses] = useState<LiveClass[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/live-classes/")
      .then((res) => setClasses(res.data.results ?? res.data))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">Live Classes</h1>
      <p className="mt-1 text-sm text-slate-500">
        Join for real-time teaching and Q&amp;A, or catch the replay if you missed it.
      </p>

      {loading ? (
        <p className="mt-6 text-sm text-slate-500">Loading...</p>
      ) : (
        <ul className="mt-6 space-y-3">
          {classes.map((lc) => (
            <li key={lc.id} className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="flex items-center justify-between">
                <div>
                  <div className="flex items-center gap-2">
                    <p className="font-medium text-slate-900">{lc.title}</p>
                    <span className={`rounded-full px-2 py-0.5 text-xs font-semibold ${statusStyles[lc.status]}`}>
                      {lc.status}
                    </span>
                  </div>
                  <p className="mt-1 text-sm text-slate-500">
                    {new Date(lc.scheduled_start).toLocaleString()}
                  </p>
                </div>
                <Link href={`/live-classes/${lc.id}`} className="text-sm font-medium text-blue-700">
                  {lc.status === "ended" && lc.recording_url ? "Watch replay →" : "View →"}
                </Link>
              </div>
            </li>
          ))}
          {classes.length === 0 && <p className="text-sm text-slate-500">No live classes scheduled yet.</p>}
        </ul>
      )}
    </div>
  );
}
