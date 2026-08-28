"use client";

import { useEffect, useRef } from "react";

declare global {
  interface Window {
    JitsiMeetExternalAPI?: new (domain: string, options: Record<string, unknown>) => unknown;
  }
}

export default function JitsiEmbed({
  domain,
  roomName,
  jwt,
  displayName,
}: {
  domain: string;
  roomName: string;
  jwt: string | null;
  displayName: string;
}) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let api: { dispose: () => void } | null = null;
    let cancelled = false;

    const mount = () => {
      if (cancelled || !containerRef.current || !window.JitsiMeetExternalAPI) return;
      api = new window.JitsiMeetExternalAPI(domain, {
        roomName,
        jwt: jwt || undefined,
        parentNode: containerRef.current,
        width: "100%",
        height: "100%",
        userInfo: { displayName },
        configOverwrite: { prejoinPageEnabled: false },
      }) as { dispose: () => void };
    };

    if (window.JitsiMeetExternalAPI) {
      mount();
    } else {
      const script = document.createElement("script");
      script.src = `https://${domain}/external_api.js`;
      script.async = true;
      script.onload = mount;
      document.body.appendChild(script);
    }

    return () => {
      cancelled = true;
      api?.dispose();
    };
  }, [domain, roomName, jwt, displayName]);

  return <div ref={containerRef} className="h-[70vh] w-full overflow-hidden rounded-lg bg-black" />;
}
