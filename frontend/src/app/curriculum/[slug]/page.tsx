"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { ClassLevelDetail } from "@/types";

export default function ClassLevelPage() {
  const params = useParams<{ slug: string }>();
  const [level, setLevel] = useState<ClassLevelDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get(`/curriculum/class-levels/${params.slug}/`)
      .then((res) => setLevel(res.data))
      .finally(() => setLoading(false));
  }, [params.slug]);

  if (loading) return <p className="mx-auto max-w-5xl px-4 py-10 text-sm text-slate-500">Loading...</p>;
  if (!level) return <p className="mx-auto max-w-5xl px-4 py-10 text-sm text-slate-500">Not found.</p>;

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <Link href="/curriculum" className="text-sm text-blue-700">
        ← All class levels
      </Link>
      <h1 className="mt-2 text-2xl font-bold text-slate-900">{level.name}</h1>
      {level.description && <p className="mt-1 text-sm text-slate-500">{level.description}</p>}

      <div className="mt-6 space-y-8">
        {level.terms.map((term) => (
          <div key={term.id}>
            <h2 className="text-lg font-semibold text-slate-900">{term.name}</h2>
            {term.topics.length === 0 ? (
              <p className="mt-1 text-sm text-slate-500">No topics published yet.</p>
            ) : (
              <div className="mt-3 grid gap-3 sm:grid-cols-2">
                {term.topics.map((topic) => (
                  <div key={topic.id} className="rounded-lg border border-slate-200 bg-white p-4">
                    <h3 className="font-medium text-slate-900">{topic.title}</h3>
                    {topic.summary && <p className="mt-1 text-sm text-slate-500">{topic.summary}</p>}
                    <div className="mt-3 flex gap-4 text-sm">
                      <Link
                        href={`/curriculum/lessons?topic=${topic.id}`}
                        className="font-medium text-blue-700"
                      >
                        {topic.lesson_count} lesson{topic.lesson_count !== 1 && "s"} →
                      </Link>
                      <Link href={`/quizzes?topic=${topic.id}`} className="font-medium text-blue-700">
                        {topic.quiz_count} quiz{topic.quiz_count !== 1 && "zes"} →
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
