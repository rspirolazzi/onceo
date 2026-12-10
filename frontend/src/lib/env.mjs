// Shared by the start script (plain Node.js) and the app.
export const PLACEHOLDER = "change-me";
export const REQUIRED = ["API_URL", "X_TOKEN", "NEXTAUTH_SECRET", "NEXTAUTH_URL"];

export function isConfigured(value) {
    const text = (value ?? "").trim();
    return text !== "" && text !== PLACEHOLDER;
}

/** Returns the error message, or null when the configuration is valid. Never includes values. */
export function configurationError(env) {
    const missing = REQUIRED.filter((name) => !isConfigured(env[name]));
    if (missing.length === 0) return null;
    return [
        "Configuration error in frontend:",
        ...missing.map((name) => `  - ${name} is missing or still has the placeholder value`),
        "Set it in the .env file at the project root. Use .env.example as a template.",
    ].join("\n");
}
