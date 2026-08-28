"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import AuthGuard from "@/components/AuthGuard";
import JitsiEmbed from "@/components/JitsiEmbed";
import { api, apiErrorMessage } from "@/lib/api";
import type { JoinInfo, LiveClass } from "@/types";

function LiveClassContent() {
  const params = useParams<{ id: string }>();
  const [liveClass, setLiveClass] = useState<LiveClass | null>(null);
  const [joinInfo, setJoinInfo] = useState<JoinInfo | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get(`/live-classes/${params.id}/`).then((res) => setLiveClass(res.data)).finally(() => setLoading(false));
  }, [params.id]);

  const handleJoin = async () => {
    setError("");
    try {
      const { data } = await api.post(`/live-classes/${params.id}/join/`);
      setJoinInfo(data);
    } catch (err) {
      setError(apiErrorMessage(err));
    }
  };

  if (loading) return <p className="mx-auto max-w-4xl px-4 py-10 text-sm text-slate-500">Loading...</p>;
  if (!liveClass) return null;

  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">{liveClass.title}</h1>
      <p className="mt-1 text-sm text-slate-500">
        {new Date(liveClass.scheduled_start).toLocaleString()} — {liveClass.status}
      </p>
      {liveClass.description && <p className="mt-3 text-sm text-slate-600">{liveClass.description}</p>}

      {error && (
        <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          {error}{" "}
          <Link href="/subscription" className="font-semibold underline">
            View plans →
          </Link>
        </div>
      )}

      <div className="mt-6">
        {liveClass.status === "ended" && liveClass.recording_url ? (
          <div className="aspect-video overflow-hidden rounded-lg bg-black">
            <iframe src={liveClass.recording_url} className="h-full w-full" allowFullScreen />
          </div>
        ) : joinInfo ? (
          <JitsiEmbed
            domain={joinInfo.domain}
            roomName={joinInfo.room_name}
            jwt={joinInfo.jwt}
            displayName={joinInfo.display_name}
          />
        ) : (
          <button
            onClick={handleJoin}
            className="rounded-md bg-blue-700 px-5 py-2.5 font-semibold text-white hover:bg-blue-800"
          >
            Join live class
          </button>
        )}
      </div>
    </div>
  );
}

export default function LiveClassPage() {
  return (
    <AuthGuard>
      <LiveClassContent />
    </AuthGuard>
  );
}
