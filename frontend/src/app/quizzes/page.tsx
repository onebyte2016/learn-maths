"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { Quiz } from "@/types";

function QuizzesList() {
  const searchParams = useSearchParams();
  const topicId = searchParams.get("topic");
  const [quizzes, setQuizzes] = useState<Quiz[]>([]);
  const [filter, setFilter] = useState<"" | "topic_quiz" | "mock_exam">("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const params: Record<string, string> = {};
    if (topicId) params.topic = topicId;
    if (filter) params.type = filter;
    // eslint-disable-next-line react-hooks/set-state-in-effect -- re-show loading whenever the filter/topic changes
    setLoading(true);
    api
      .get("/quizzes/", { params })
      .then((res) => setQuizzes(res.data.results ?? res.data))
      .finally(() => setLoading(false));
  }, [topicId, filter]);

  return (
    <>
      <div className="mt-4 flex gap-2 text-sm">
        {[
          { key: "", label: "All" },
          { key: "topic_quiz", label: "Topic Quizzes" },
          { key: "mock_exam", label: "Mock Exams" },
        ].map((f) => (
          <button
            key={f.key}
            onClick={() => setFilter(f.key as typeof filter)}
            className={`rounded-full px-4 py-1.5 font-medium ${
              filter === f.key ? "bg-blue-700 text-white" : "bg-white text-slate-600 border border-slate-300"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {loading ? (
        <p className="mt-6 text-sm text-slate-500">Loading...</p>
      ) : (
        <ul className="mt-6 space-y-3">
          {quizzes.map((quiz) => (
            <li key={quiz.id} className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium text-slate-900">{quiz.title}</p>
                  <p className="mt-1 text-xs text-slate-400">
                    {quiz.question_count} question{quiz.question_count !== 1 && "s"}
                    {quiz.time_limit_minutes > 0 && ` · ${quiz.time_limit_minutes} min`}
                    {quiz.exam_board && ` · ${quiz.exam_board.toUpperCase()}${quiz.exam_year ? " " + quiz.exam_year : ""}`}
                  </p>
                </div>
                <Link href={`/quizzes/${quiz.id}`} className="text-sm font-medium text-blue-700">
                  Start →
                </Link>
              </div>
            </li>
          ))}
          {quizzes.length === 0 && <p className="text-sm text-slate-500">No quizzes found.</p>}
        </ul>
      )}
    </>
  );
}

export default function QuizzesPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">Quizzes &amp; Mock Exams</h1>
      <p className="mt-1 text-sm text-slate-500">
        Short topic quizzes with instant feedback, plus timed WAEC/NECO/JAMB mock exams.
      </p>

      <Suspense fallback={<p className="mt-6 text-sm text-slate-500">Loading...</p>}>
        <QuizzesList />
      </Suspense>
    </div>
  );
}
