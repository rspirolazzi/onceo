import { isConfigured } from "@/lib/env.mjs";

export type LegalOwner = { name?: string; email?: string; address?: string; complete: boolean };

/** Who is responsible for Onceo. Optional variables from .env, read on the server. */
export function getLegalOwner(): LegalOwner {
    const read = (name: string) => {
        const value = process.env[name]?.trim();
        return isConfigured(value) ? value : undefined;
    };
    const owner = { name: read("LEGAL_OWNER"), email: read("LEGAL_CONTACT_EMAIL"), address: read("LEGAL_ADDRESS") };
    return { ...owner, complete: Boolean(owner.name && owner.email && owner.address) };
}
