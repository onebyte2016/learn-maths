"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import { api } from "@/lib/api";
import type { AttemptResult } from "@/types";

function ResultContent() {
  const params = useParams<{ id: string }>();
  const [result, setResult] = useState<AttemptResult | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get(`/quizzes/attempts/${params.id}/`)
      .then((res) => setResult(res.data))
      .finally(() => setLoading(false));
  }, [params.id]);

  if (loading) return <p className="mx-auto max-w-3xl px-4 py-10 text-sm text-slate-500">Loading...</p>;
  if (!result) return null;

  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">{result.quiz.title} — Result</h1>

      <div className="mt-4 rounded-lg border border-slate-200 bg-white p-6 text-center">
        <p className="text-4xl font-bold text-blue-700">{result.percentage}%</p>
        <p className="mt-1 text-sm text-slate-500">
          {result.score} out of {result.total_questions} correct
        </p>
      </div>

      <div className="mt-8 space-y-4">
        {result.answers.map((a, idx) => (
          <div
            key={a.id}
            className={`rounded-lg border p-4 ${a.is_correct ? "border-green-200 bg-green-50" : "border-red-200 bg-red-50"}`}
          >
            <p className="font-medium text-slate-900">
              {idx + 1}. {a.question.text}
            </p>
            <p className="mt-2 text-sm">
              {a.is_correct ? "✅ Correct" : "❌ Incorrect"}
              {!a.is_correct && a.correct_choice && (
                <span className="ml-1 text-slate-600">— correct answer: {a.correct_choice.text}</span>
              )}
            </p>
          </div>
        ))}
      </div>

      <div className="mt-8 flex gap-4">
        <Link href="/quizzes" className="text-sm font-medium text-blue-700">
          ← Back to quizzes
        </Link>
        <Link href="/progress" className="text-sm font-medium text-blue-700">
          View my progress →
        </Link>
      </div>
    </div>
  );
}

export default function AttemptResultPage() {
  return (
    <AuthGuard>
      <ResultContent />
    </AuthGuard>
  );
}
