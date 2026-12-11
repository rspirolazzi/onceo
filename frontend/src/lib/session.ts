import jwt from "jsonwebtoken";
import type { Account, Session } from "next-auth";
import type { JWT } from "next-auth/jwt";
import { apiBackend } from "@/lib/backend";

// The backend token lasts 1 hour; the account is checked again every 10 minutes, so a new version of
// the terms or a deleted account is noticed quickly (research R2).
export const BACKEND_TOKEN_SECONDS = 60 * 60;
export const CHECK_EVERY_MS = 10 * 60 * 1000;

type Login = { provider: string; id: string; email: string };
type Account_ = { _id: string; name: string; accepted: boolean; has_photo?: boolean };

/** Token for the backend. _id and accepted only travel when the account exists and accepted the terms. */
export function backendToken(login: Login, account?: Account_ | null): string {
    const claims: Record<string, unknown> = { provider: login.provider, id: login.id, email: login.email };
    if (account) {
        claims._id = account._id;
        if (account.accepted) claims.accepted = true;
    }
    return jwt.sign(claims, process.env.NEXTAUTH_SECRET as string, { expiresIn: BACKEND_TOKEN_SECONDS });
}

/** The account of this Google login: null if it was never created, undefined if the backend did not answer. */
export async function fetchAccount(login: Login): Promise<Account_ | null | undefined> {
    try {
        const response = await apiBackend.request({
            method: "get",
            url: "/users/me",
            headers: { Authorization: `Bearer ${backendToken(login)}` },
            validateStatus: () => true,
        });
        if (response.status === 404) return null;
        if (response.status !== 200) return undefined;
        const { _id, name, accepted, has_photo } = response.data as Account_;
        return { _id, name, accepted: accepted === true, has_photo: has_photo === true };
    } catch {
        return undefined;
    }
}

type JwtArgs = { token: JWT; account?: Account | null; trigger?: string };

/** NextAuth jwt callback: keeps the login, the account state and a fresh backend token. */
export async function jwtCallback({ token, account, trigger }: JwtArgs, now = Date.now()): Promise<JWT> {
    if (account) {
        // Just signed in with Google. Nothing is saved in the backend until the registration form.
        token.provider = account.provider;
        token.loginId = account.providerAccountId;
        token.checkedAt = 0;
    }
    // Google's photo is neither kept nor shown (FR-008)
    delete token.picture;

    const login = { provider: token.provider as string, id: token.loginId as string, email: token.email as string };
    if (!login.provider || !login.id || !login.email) return token;

    const due = trigger === "update" || now - Number(token.checkedAt ?? 0) >= CHECK_EVERY_MS;
    if (due) {
        const found = await fetchAccount(login);
        if (found !== undefined) {
            token.accountId = found?._id;
            token.accountName = found?.name;
            token.accepted = found?.accepted ?? false;
            token.hasPhoto = found?.has_photo ?? false;
            token.checkedAt = now;
        }
        token.jwt = backendToken(login, token.accountId ? { _id: token.accountId as string, name: "", accepted: token.accepted === true } : null);
    }
    return token;
}

/** NextAuth session callback: what the pages can read. */
export function sessionCallback({ session, token }: { session: Session; token: JWT }): Session {
    session.user = {
        name: (token.accountName as string) ?? token.name,
        email: token.email,
        registered: Boolean(token.accountId),
        accepted: token.accepted === true,
        hasPhoto: token.hasPhoto === true,
        jwt: token.jwt as string,
    };
    return session;
}
