"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/authStore";

const links = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/curriculum", label: "Lessons" },
  { href: "/quizzes", label: "Quizzes & Mock Exams" },
  { href: "/live-classes", label: "Live Classes" },
  { href: "/progress", label: "My Progress" },
  { href: "/subscription", label: "Subscription" },
];

export default function Navbar() {
  const { user, logout, hydrated } = useAuthStore();
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  return (
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <Link href="/" className="text-lg font-bold text-blue-700">
          MathPrep
        </Link>

        {hydrated && user && (
          <nav className="hidden gap-5 text-sm font-medium text-slate-600 md:flex">
            {links
              .filter((l) => user.role !== "parent" || l.href === "/progress" || l.href === "/dashboard")
              .map((l) => (
                <Link key={l.href} href={l.href} className="hover:text-blue-700">
                  {l.label}
                </Link>
              ))}
            {user.role === "parent" && (
              <Link href="/parent" className="hover:text-blue-700">
                My Children
              </Link>
            )}
          </nav>
        )}

        <div className="flex items-center gap-3">
          {hydrated && user ? (
            <>
              <span className="hidden text-sm text-slate-500 sm:inline">
                {user.first_name || user.email}
              </span>
              <button
                onClick={handleLogout}
                className="rounded-md border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
              >
                Log out
              </button>
            </>
          ) : (
            <>
              <Link
                href="/login"
                className="rounded-md px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
              >
                Log in
              </Link>
              <Link
                href="/register"
                className="rounded-md bg-blue-700 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-800"
              >
                Get started
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
