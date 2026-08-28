import type { Metadata } from "next";
import "./globals.css";
import Navbar from "@/components/Navbar";

export const metadata: Metadata = {
  title: "MathPrep — On-Demand & Live Mathematics Learning",
  description: "Structured video lessons, quizzes, live classes and WAEC/NECO/JAMB mock exams.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full flex flex-col bg-slate-50 font-sans">
        <Navbar />
        <main className="flex-1">{children}</main>
        <footer className="border-t border-slate-200 bg-white py-6 text-center text-sm text-slate-400">
          MathPrep — helping students master WAEC, NECO & JAMB mathematics.
        </footer>
      </body>
    </html>
  );
}
