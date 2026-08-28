"use client";

import { useParams, useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import { api, apiErrorMessage } from "@/lib/api";
import type { QuizAttempt, QuizDetail } from "@/types";
import Link from "next/link";

function TakeQuizContent() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const [quiz, setQuiz] = useState<QuizDetail | null>(null);
  const [attempt, setAttempt] = useState<QuizAttempt | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [feedback, setFeedback] = useState<Record<number, boolean>>({});
  const [secondsLeft, setSecondsLeft] = useState<number | null>(null);
  const deadlineRef = useRef<number | null>(null);

  useEffect(() => {
    api
      .post(`/quizzes/${params.id}/start/`)
      .then((res) => {
        setQuiz(res.data.quiz);
        setAttempt(res.data.attempt);
        if (res.data.quiz.time_limit_minutes > 0) {
          const started = new Date(res.data.attempt.started_at).getTime();
          deadlineRef.current = started + res.data.quiz.time_limit_minutes * 60 * 1000;
        }
      })
      .catch((err) => setError(apiErrorMessage(err)))
      .finally(() => setLoading(false));
  }, [params.id]);

  const selectChoice = async (questionId: number, choiceId: number) => {
    if (!attempt) return;
    setAnswers((a) => ({ ...a, [questionId]: choiceId }));
    try {
      const { data } = await api.post(`/quizzes/attempts/${attempt.id}/answer/`, {
        question_id: questionId,
        choice_id: choiceId,
      });
      setFeedback((f) => ({ ...f, [questionId]: data.is_correct }));
    } catch (err) {
      setError(apiErrorMessage(err));
    }
  };

  const handleSubmit = async () => {
    if (!attempt || submitting) return;
    setSubmitting(true);
    try {
      await api.post(`/quizzes/attempts/${attempt.id}/submit/`);
      router.push(`/quizzes/attempts/${attempt.id}`);
    } catch (err) {
      setError(apiErrorMessage(err));
      setSubmitting(false);
    }
  };

  useEffect(() => {
    if (!deadlineRef.current) return;
    const tick = () => {
      const left = Math.max(0, Math.round((deadlineRef.current! - Date.now()) / 1000));
      setSecondsLeft(left);
      if (left === 0) handleSubmit();
    };
    tick();
    const interval = setInterval(tick, 1000);
    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [attempt?.id]);

  if (loading) return <p className="mx-auto max-w-3xl px-4 py-10 text-sm text-slate-500">Loading...</p>;

  if (error && !quiz) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-10">
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-6 text-amber-800">
          <p>{error}</p>
          <Link href="/subscription" className="mt-3 inline-block font-semibold underline">
            View subscription plans →
          </Link>
        </div>
      </div>
    );
  }

  if (!quiz || !attempt) return null;

  const answeredCount = Object.keys(answers).length;

  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-900">{quiz.title}</h1>
        {secondsLeft !== null && (
          <span className="rounded-md bg-red-100 px-3 py-1 text-sm font-semibold text-red-700">
            {Math.floor(secondsLeft / 60)}:{String(secondsLeft % 60).padStart(2, "0")}
          </span>
        )}
      </div>
      <p className="mt-1 text-sm text-slate-500">
        {answeredCount} of {quiz.questions.length} answered
      </p>

      <div className="mt-6 space-y-6">
        {quiz.questions.map((q, idx) => (
          <div key={q.id} className="rounded-lg border border-slate-200 bg-white p-5">
            <p className="font-medium text-slate-900">
              {idx + 1}. {q.text}
            </p>
            <div className="mt-3 space-y-2">
              {q.choices.map((choice) => {
                const selected = answers[q.id] === choice.id;
                const showFeedback = q.id in feedback;
                const isRight = feedback[q.id] === true && selected;
                const isWrong = feedback[q.id] === false && selected;
                return (
                  <button
                    key={choice.id}
                    onClick={() => selectChoice(q.id, choice.id)}
                    className={`block w-full rounded-md border px-4 py-2 text-left text-sm ${
                      isRight
                        ? "border-green-400 bg-green-50 text-green-800"
                        : isWrong
                        ? "border-red-400 bg-red-50 text-red-800"
                        : selected
                        ? "border-blue-400 bg-blue-50"
                        : "border-slate-200 hover:bg-slate-50"
                    }`}
                  >
                    {choice.text}
                    {showFeedback && selected && (isRight ? " ✓" : " ✗")}
                  </button>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      {error && <p className="mt-4 text-sm text-red-600">{error}</p>}

      <button
        onClick={handleSubmit}
        disabled={submitting}
        className="mt-6 w-full rounded-md bg-blue-700 px-4 py-3 font-semibold text-white hover:bg-blue-800 disabled:opacity-60"
      >
        {submitting ? "Submitting..." : "Submit quiz"}
      </button>
    </div>
  );
}

export default function TakeQuizPage() {
  return (
    <AuthGuard>
      <TakeQuizContent />
    </AuthGuard>
  );
}
