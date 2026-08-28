"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { api, apiErrorMessage } from "@/lib/api";

export default function RegisterPage() {
  const router = useRouter();
  const [form, setForm] = useState({
    email: "",
    password: "",
    first_name: "",
    last_name: "",
    role: "student",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const update = (key: string, value: string) => setForm((f) => ({ ...f, [key]: value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await api.post("/auth/register/", form);
      router.push("/login?registered=1");
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto flex max-w-md flex-col px-4 py-16">
      <h1 className="text-2xl font-bold text-slate-900">Create your account</h1>
      <p className="mt-1 text-sm text-slate-500">
        Register as a student to start learning, or as a parent to follow a child&apos;s progress.
      </p>

      <form onSubmit={handleSubmit} className="mt-6 flex flex-col gap-4">
        <div className="flex gap-1 rounded-md bg-slate-100 p-1 text-sm">
          {["student", "parent"].map((r) => (
            <button
              key={r}
              type="button"
              onClick={() => update("role", r)}
              className={`flex-1 rounded px-3 py-1.5 font-medium capitalize ${
                form.role === r ? "bg-white shadow text-blue-700" : "text-slate-500"
              }`}
            >
              {r}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-2 gap-3">
          <input
            required
            placeholder="First name"
            className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={form.first_name}
            onChange={(e) => update("first_name", e.target.value)}
          />
          <input
            required
            placeholder="Last name"
            className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={form.last_name}
            onChange={(e) => update("last_name", e.target.value)}
          />
        </div>
        <input
          required
          type="email"
          placeholder="Email address"
          className="rounded-md border border-slate-300 px-3 py-2 text-sm"
          value={form.email}
          onChange={(e) => update("email", e.target.value)}
        />
        <input
          required
          type="password"
          placeholder="Password"
          minLength={8}
          className="rounded-md border border-slate-300 px-3 py-2 text-sm"
          value={form.password}
          onChange={(e) => update("password", e.target.value)}
        />

        {error && <p className="text-sm text-red-600">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="rounded-md bg-blue-700 px-4 py-2 font-semibold text-white hover:bg-blue-800 disabled:opacity-60"
        >
          {loading ? "Creating account..." : "Create account"}
        </button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-500">
        Already have an account?{" "}
        <Link href="/login" className="font-medium text-blue-700">
          Log in
        </Link>
      </p>
    </div>
  );
}
