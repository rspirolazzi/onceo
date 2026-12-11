import GoogleProvider from "next-auth/providers/google";
import { isConfigured } from "./env.mjs";

/** Google is optional: without both credentials only the public sections work. */
export function getAuthProviders() {
    const clientId = process.env.GOOGLE_CLIENT_ID;
    const clientSecret = process.env.GOOGLE_CLIENT_SECRET;
    if (!isConfigured(clientId) || !isConfigured(clientSecret)) return [];
    return [GoogleProvider({ clientId: clientId as string, clientSecret: clientSecret as string })];
}
