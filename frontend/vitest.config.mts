import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

export default defineConfig({
    // tsconfig keeps JSX for Next.js; the tests need it compiled
    esbuild: { jsx: "automatic" },
    resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
    test: { environment: "jsdom", include: ["tests/**/*.test.{ts,tsx}"] },
});
