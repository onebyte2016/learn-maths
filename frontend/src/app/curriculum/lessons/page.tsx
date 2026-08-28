"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { Lesson } from "@/types";

function LessonsList() {
  const searchParams = useSearchParams();
  const topicId = searchParams.get("topic");
  const [lessons, setLessons] = useState<Lesson[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/lessons/", { params: topicId ? { topic: topicId } : {} })
      .then((res) => setLessons(res.data.results ?? res.data))
      .finally(() => setLoading(false));
  }, [topicId]);

  if (loading) return <p className="mt-6 text-sm text-slate-500">Loading...</p>;
  if (lessons.length === 0) return <p className="mt-6 text-sm text-slate-500">No lessons published yet.</p>;

  return (
    <ul className="mt-6 space-y-3">
      {lessons.map((lesson) => (
        <li key={lesson.id} className="rounded-lg border border-slate-200 bg-white p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-slate-900">{lesson.title}</p>
              {lesson.description && <p className="mt-1 text-sm text-slate-500">{lesson.description}</p>}
              {lesson.duration_seconds > 0 && (
                <p className="mt-1 text-xs text-slate-400">
                  {Math.round(lesson.duration_seconds / 60)} min
                </p>
              )}
            </div>
            <Link href={`/lessons/${lesson.id}`} className="text-sm font-medium text-blue-700">
              Watch →
            </Link>
          </div>
        </li>
      ))}
    </ul>
  );
}

export default function LessonsByTopicPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">Lessons</h1>
      <p className="mt-1 text-sm text-slate-500">
        An active subscription unlocks playback and downloadable notes.
      </p>

      <Suspense fallback={<p className="mt-6 text-sm text-slate-500">Loading...</p>}>
        <LessonsList />
      </Suspense>
    </div>
  );
}
