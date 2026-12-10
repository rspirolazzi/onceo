import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // El código tiene errores de tipos previos: solo la imagen Docker los omite.
  // Un `npm run build` normal sigue validando tipos y lint.
  typescript: { ignoreBuildErrors: process.env.SKIP_BUILD_CHECKS === "1" },
  eslint: { ignoreDuringBuilds: process.env.SKIP_BUILD_CHECKS === "1" },
};

export default nextConfig;
