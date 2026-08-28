"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { ClassLevel } from "@/types";

export default function CurriculumPage() {
  const [levels, setLevels] = useState<ClassLevel[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/curriculum/class-levels/")
      .then((res) => setLevels(res.data.results ?? res.data))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">Curriculum</h1>
      <p className="mt-1 text-sm text-slate-500">
        Choose a class level to see its terms and topics. Watching lessons and taking quizzes
        requires an active subscription.
      </p>

      {loading ? (
        <p className="mt-6 text-sm text-slate-500">Loading...</p>
      ) : (
        <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {levels.map((lvl) => (
            <Link
              key={lvl.id}
              href={`/curriculum/${lvl.slug}`}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm hover:border-blue-300 hover:shadow"
            >
              <h3 className="font-semibold text-slate-900">{lvl.name}</h3>
              <p className="mt-1 text-sm text-slate-500">
                {lvl.description || "View terms and topics"}
              </p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
