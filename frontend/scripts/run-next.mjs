// Loads the .env file at the project root, checks it and starts Next.js.
// Next.js only looks for .env files in its own folder.
import { existsSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { configurationError } from "../src/lib/env.mjs";

const rootEnv = fileURLToPath(new URL("../../.env", import.meta.url));
const oldEnv = fileURLToPath(new URL("../.env", import.meta.url));

// An empty variable counts as undefined, so the file can provide it
for (const [name, value] of Object.entries(process.env)) {
    if (value === "") delete process.env[name];
}
// Variables that are already defined win over the file
if (existsSync(rootEnv)) process.loadEnvFile(rootEnv);

if (existsSync(oldEnv)) {
    console.warn("frontend/.env is obsolete: move its values to the .env file at the project root and delete it.");
}

const error = configurationError(process.env);
if (error) {
    console.error(error);
    process.exit(1);
}

const nextBin = createRequire(import.meta.url).resolve("next/dist/bin/next");
process.argv = [process.argv[0], nextBin, ...process.argv.slice(2)];
createRequire(import.meta.url)(nextBin);
