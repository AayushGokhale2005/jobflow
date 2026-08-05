import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  images: {
    remotePatterns: [
      { protocol: "https", hostname: "**" },
      { protocol: "http", hostname: "localhost" },
    ],
  },
  async rewrites() {
    // Server-side proxy so browsers only talk to the frontend origin
    // (works with a single Cloudflare free Quick Tunnel to this computer).
    const backendOrigin = (
      process.env.BACKEND_INTERNAL_URL || "http://localhost:8000"
    ).replace(/\/$/, "");
    return [
      {
        source: "/backend/:path*",
        destination: `${backendOrigin}/:path*`,
      },
    ];
  },
};

export default nextConfig;
