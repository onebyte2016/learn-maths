"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import { api, apiErrorMessage } from "@/lib/api";
import type { LessonDetail } from "@/types";

function LessonContent() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get(`/lessons/${params.id}/`)
      .then((res) => setLesson(res.data))
      .catch((err) => setError(apiErrorMessage(err)))
      .finally(() => setLoading(false));
  }, [params.id]);

  const markComplete = async () => {
    if (!lesson) return;
    await api.post("/lessons/progress/", {
      lesson: lesson.id,
      watched_seconds: lesson.duration_seconds,
      completed: true,
    });
    alert("Marked as complete!");
  };

  if (loading) return <p className="mx-auto max-w-4xl px-4 py-10 text-sm text-slate-500">Loading...</p>;

  if (error) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-10">
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-6 text-amber-800">
          <p>{error}</p>
          <Link href="/subscription" className="mt-3 inline-block font-semibold underline">
            View subscription plans →
          </Link>
        </div>
      </div>
    );
  }

  if (!lesson) return null;

  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">{lesson.title}</h1>
      {lesson.description && <p className="mt-1 text-sm text-slate-500">{lesson.description}</p>}

      <div className="mt-6 aspect-video overflow-hidden rounded-lg bg-black">
        {lesson.playback_url ? (
          <iframe
            src={lesson.playback_url}
            className="h-full w-full"
            allow="accelerometer; gyroscope; autoplay; encrypted-media; picture-in-picture"
            allowFullScreen
          />
        ) : (
          <div className="flex h-full items-center justify-center text-sm text-slate-400">
            Video not uploaded yet.
          </div>
        )}
      </div>

      <button
        onClick={markComplete}
        className="mt-4 rounded-md bg-blue-700 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800"
      >
        Mark as watched
      </button>

      {lesson.notes.length > 0 && (
        <div className="mt-8">
          <h2 className="text-lg font-semibold text-slate-900">Lesson notes</h2>
          <ul className="mt-2 space-y-2">
            {lesson.notes.map((note) => (
              <li key={note.id}>
                <a
                  href={note.file}
                  target="_blank"
                  rel="noreferrer"
                  className="text-sm font-medium text-blue-700 hover:underline"
                >
                  📄 {note.title}
                </a>
              </li>
            ))}
          </ul>
        </div>
      )}

      <button onClick={() => router.back()} className="mt-8 text-sm text-slate-500">
        ← Back
      </button>
    </div>
  );
}

export default function LessonPage() {
  return (
    <AuthGuard>
      <LessonContent />
    </AuthGuard>
  );
}
