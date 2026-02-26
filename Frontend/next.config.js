/** @type {import('next').NextConfig} */
module.exports = {
  output: "standalone",
  skipMiddlewareUrlNormalize: true,
  skipTrailingSlashRedirect: true,
  experimental: {
    // This is needed for standalone output to work correctly
    outputFileTracingRoot: undefined,
  },
  // Proxy all /api/* calls to the FastAPI backend
  async rewrites() {
    const backendUrl = process.env.BACKEND_URL || "http://localhost:8001";
    return [
      {
        source: "/api/:path*",
        destination: `${backendUrl}/api/:path*`,
      },
    ];
  },
};
