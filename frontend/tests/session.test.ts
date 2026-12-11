import jwt from "jsonwebtoken";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const request = vi.fn();
vi.mock("@/lib/backend", () => ({ apiBackend: { request: (...args: unknown[]) => request(...args) } }));

const { jwtCallback, sessionCallback, CHECK_EVERY_MS, BACKEND_TOKEN_SECONDS } = await import("@/lib/session");
const { needsRegistration } = await import("@/components/AcceptanceGate");

const SECRET = "test-secret-with-at-least-32-characters";
const google = { provider: "google", providerAccountId: "g-1", type: "oauth" } as any;
const claims = (token: any) => jwt.verify(token.jwt, SECRET) as Record<string, any>;
const account = (data: object | null, status = data ? 200 : 404) => request.mockResolvedValue({ status, data });

beforeEach(() => vi.stubEnv("NEXTAUTH_SECRET", SECRET));
afterEach(() => {
    vi.unstubAllEnvs();
    request.mockReset();
});

const signIn = () => jwtCallback({ token: { email: "ana@example.com", name: "Ana", picture: "https://lh3/x" }, account: google }, 1_000_000);

describe("jwtCallback", () => {
    it("without an account, the backend token carries neither _id nor acceptance", async () => {
        account(null);
        const token = await signIn();
        expect(claims(token)).toMatchObject({ provider: "google", id: "g-1", email: "ana@example.com" });
        expect(claims(token)).not.toHaveProperty("_id");
        expect(claims(token)).not.toHaveProperty("accepted");
        expect(token.picture).toBeUndefined();
    });

    it("with the current terms accepted, it carries _id and accepted", async () => {
        account({ _id: "64b0", name: "Ana P.", accepted: true });
        const token = await signIn();
        expect(claims(token)).toMatchObject({ _id: "64b0", accepted: true });
        const exp = claims(token).exp - claims(token).iat;
        expect(exp).toBe(BACKEND_TOKEN_SECONDS);
    });

    it("an account that has not accepted the current version only carries _id", async () => {
        account({ _id: "64b0", name: "Ana", accepted: false });
        const token = await signIn();
        expect(claims(token)._id).toBe("64b0");
        expect(claims(token)).not.toHaveProperty("accepted");
    });

    it("checks the account again after 10 minutes, or when the page asks for an update", async () => {
        account(null);
        let token = await signIn();
        expect(request).toHaveBeenCalledTimes(1);
        token = await jwtCallback({ token }, 1_000_000 + CHECK_EVERY_MS - 1);
        expect(request).toHaveBeenCalledTimes(1);
        account({ _id: "64b0", name: "Ana", accepted: true });
        token = await jwtCallback({ token, trigger: "update" }, 1_000_000 + 1);
        expect(claims(token).accepted).toBe(true);
        account({ _id: "64b0", name: "Ana", accepted: false });
        token = await jwtCallback({ token }, 1_000_001 + CHECK_EVERY_MS);
        expect(request).toHaveBeenCalledTimes(3);
        expect(claims(token)).not.toHaveProperty("accepted");
    });

    it("keeps the previous state when the backend does not answer", async () => {
        account({ _id: "64b0", name: "Ana", accepted: true });
        const token = await signIn();
        request.mockRejectedValue(new Error("down"));
        const later = await jwtCallback({ token }, 1_000_000 + CHECK_EVERY_MS);
        expect(later.accepted).toBe(true);
    });
});

describe("sessionCallback", () => {
    it("exposes no Google photo and says whether the account exists and accepted", async () => {
        account({ _id: "64b0", name: "Ana P.", accepted: false, has_photo: true });
        const token = await signIn();
        const session = sessionCallback({ session: { expires: "" } as any, token });
        expect(session.user).toEqual({ name: "Ana P.", email: "ana@example.com", registered: true, accepted: false, hasPhoto: true, jwt: token.jwt });
    });
});

describe("needsRegistration", () => {
    it("sends people without the current acceptance from their teams to the form", () => {
        expect(needsRegistration("/my-team", true, false)).toBe(true);
        expect(needsRegistration("/my-team/abc/manage", false, false)).toBe(true);
        expect(needsRegistration("/my-team", true, true)).toBe(false);
        expect(needsRegistration("/profile", false, false)).toBe(true);
        expect(needsRegistration("/profile", true, false)).toBe(false);
        for (const path of ["/", "/teams", "/fixtures/2023", "/rules", "/legal/terminos"]) {
            expect(needsRegistration(path, false, false)).toBe(false);
        }
    });
});
