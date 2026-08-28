import Link from "next/link";

const features = [
  {
    title: "On-Demand Video Lessons",
    body: "Structured, topic-by-topic video lessons organized by class level and term, with downloadable notes and worksheets.",
  },
  {
    title: "Live Interactive Classes",
    body: "Join scheduled live classes for real-time teaching and Q&A. Missed one? Every class is recorded for replay.",
  },
  {
    title: "Quizzes & Exam Prep",
    body: "Auto-graded quizzes after every topic, plus timed mock exams built on real WAEC, NECO & JAMB past questions.",
  },
  {
    title: "Performance Dashboard",
    body: "See exactly which topics you're strong in and which need more work, scored automatically after every attempt.",
  },
];

export default function Home() {
  return (
    <div>
      <section className="bg-gradient-to-b from-blue-700 to-blue-800 px-4 py-20 text-center text-white">
        <h1 className="mx-auto max-w-3xl text-4xl font-bold sm:text-5xl">
          Give students a place where mathematics finally makes sense.
        </h1>
        <p className="mx-auto mt-4 max-w-2xl text-lg text-blue-100">
          On-demand video lessons, live classes, and rigorous WAEC/NECO/JAMB exam prep — all
          under one monthly subscription.
        </p>
        <div className="mt-8 flex justify-center gap-4">
          <Link
            href="/register"
            className="rounded-md bg-white px-6 py-3 font-semibold text-blue-800 hover:bg-blue-50"
          >
            Start learning
          </Link>
          <Link
            href="/curriculum"
            className="rounded-md border border-white/60 px-6 py-3 font-semibold text-white hover:bg-white/10"
          >
            Browse curriculum
          </Link>
        </div>
      </section>

      <section className="mx-auto grid max-w-6xl gap-6 px-4 py-16 sm:grid-cols-2 lg:grid-cols-4">
        {features.map((f) => (
          <div key={f.title} className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h3 className="font-semibold text-slate-900">{f.title}</h3>
            <p className="mt-2 text-sm text-slate-600">{f.body}</p>
          </div>
        ))}
      </section>

      <section className="bg-white px-4 py-16">
        <div className="mx-auto max-w-3xl text-center">
          <h2 className="text-2xl font-bold text-slate-900">How it works</h2>
          <ol className="mt-6 space-y-3 text-left text-slate-700">
            <li>1. Register and select your class level or exam goal (e.g. SS2, JAMB 2027).</li>
            <li>2. Subscribe monthly by card, bank transfer, or USSD.</li>
            <li>3. Watch structured video lessons, topic by topic, at your own pace.</li>
            <li>4. Take a short quiz after each topic and see results instantly.</li>
            <li>5. Join scheduled live classes for real-time teaching and Q&amp;A.</li>
            <li>6. Switch into timed mock-exam mode as WAEC/JAMB approaches.</li>
          </ol>
        </div>
      </section>
    </div>
  );
}
