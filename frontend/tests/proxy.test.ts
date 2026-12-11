import { NextRequest } from "next/server";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const request = vi.fn();
const getToken = vi.fn();
vi.mock("@/lib/backend", () => ({ apiBackend: { request: (...args: unknown[]) => request(...args) } }));
vi.mock("next-auth/jwt", () => ({ getToken: (...args: unknown[]) => getToken(...args) }));

const { GET, POST, PUT } = await import("@/app/api/v1/[...slug]/route");

const context = (...slug: string[]) => ({ params: Promise.resolve({ slug }) });
const backend = (status: number, data = Buffer.alloc(0), type?: string) =>
    request.mockResolvedValue({ status, data, headers: type ? { "content-type": type } : {} });

beforeEach(() => {
    getToken.mockResolvedValue(null);
    backend(200, Buffer.from("[]"), "application/json");
});

afterEach(() => {
    request.mockReset();
    getToken.mockReset();
});

describe("proxy to the gateway", () => {
    it("forwards only Authorization, Content-Type and Accept", async () => {
        const incoming = new NextRequest("http://localhost/api/v1/my-team/teams?x=1", {
            method: "POST",
            headers: {
                authorization: "Bearer page-token", "content-type": "application/json", accept: "application/json",
                cookie: "next-auth.session-token=secret", "user-agent": "browser", "x-token": "fake",
            },
            body: JSON.stringify({ name: "Mi once" }),
        });
        await POST(incoming, context("my-team", "teams"));
        const sent = request.mock.calls[0][0];
        expect(sent.url).toBe("/my-team/teams?x=1");
        expect(Object.keys(sent.headers).sort()).toEqual(["accept", "authorization", "content-type"]);
        expect(sent.headers.authorization).toBe("Bearer page-token");
        expect(JSON.parse(Buffer.from(sent.data).toString())).toEqual({ name: "Mi once" });
    });

    it("adds the session token when the page does not send one", async () => {
        getToken.mockResolvedValue({ jwt: "session-token" });
        await GET(new NextRequest("http://localhost/api/v1/users/me/photo"), context("users", "me", "photo"));
        expect(request.mock.calls[0][0].headers.authorization).toBe("Bearer session-token");
    });

    it("keeps the status, type and body of the backend", async () => {
        const cases: [number, Buffer, string | undefined][] = [
            [404, Buffer.from('{"detail":"Team not found"}'), "application/json"],
            [403, Buffer.from('{"detail":"Forbidden"}'), "application/json"],
            [204, Buffer.alloc(0), undefined],
            [200, Buffer.from([0x52, 0x49, 0x46, 0x46]), "image/webp"],
        ];
        for (const [status, data, type] of cases) {
            backend(status, data, type);
            const response = await GET(new NextRequest("http://localhost/api/v1/my-team/teams/1"), context("my-team", "teams", "1"));
            expect(response.status).toBe(status);
            expect(Buffer.from(await response.arrayBuffer())).toEqual(data);
            if (type) expect(response.headers.get("content-type")).toBe(type);
        }
    });

    it("sends binary bodies unchanged", async () => {
        const photo = Buffer.from([0xff, 0xd8, 0xff, 0x00, 0x10]);
        await PUT(new NextRequest("http://localhost/api/v1/users/me/photo", {
            method: "PUT", headers: { "content-type": "image/jpeg" }, body: photo,
        }), context("users", "me", "photo"));
        expect(Buffer.from(request.mock.calls[0][0].data)).toEqual(photo);
    });

    it("answers 502 when the gateway does not answer", async () => {
        request.mockRejectedValue(new Error("ECONNREFUSED"));
        const response = await GET(new NextRequest("http://localhost/api/v1/league/teams"), context("league", "teams"));
        expect(response.status).toBe(502);
    });
});
