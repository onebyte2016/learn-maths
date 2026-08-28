import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Produces a minimal, self-contained server bundle (.next/standalone) --
  // ideal for a small Docker image that doesn't need the full node_modules tree.
  output: "standalone",
};

export default nextConfig;
