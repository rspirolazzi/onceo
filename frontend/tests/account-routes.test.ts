import { NextRequest } from "next/server";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const request = vi.fn();
const getToken = vi.fn();
vi.mock("@/lib/backend", () => ({ apiBackend: { request: (...args: unknown[]) => request(...args) } }));
vi.mock("next-auth/jwt", () => ({ getToken: (...args: unknown[]) => getToken(...args) }));

const account = await import("@/app/api/account/route");
const photo = await import("@/app/api/account/photo/route");

const answers = (...statuses: (number | Error)[]) => {
    for (const status of statuses) {
        if (status instanceof Error) request.mockRejectedValueOnce(status);
        else request.mockResolvedValueOnce({ status, data: Buffer.alloc(0), headers: {} });
    }
};
const remove = () => account.DELETE(new NextRequest("http://localhost/api/account", { method: "DELETE" }));
const steps = () => request.mock.calls.map(([sent]) => `${sent.method} ${sent.url}`);

beforeEach(() => getToken.mockResolvedValue({ jwt: "backend-token", accountId: "64b0" }));
afterEach(() => {
    request.mockReset();
    getToken.mockReset();
});

describe("DELETE /api/account", () => {
    it("deletes the teams first and then the account, with the session token", async () => {
        answers(204, 204);
        expect((await remove()).status).toBe(204);
        expect(steps()).toEqual(["delete /my-team/teams", "delete /users/me"]);
        expect(request.mock.calls[0][0].headers.Authorization).toBe("Bearer backend-token");
    });

    it("keeps the account when the teams cannot be deleted", async () => {
        answers(500);
        expect((await remove()).status).toBe(502);
        expect(steps()).toEqual(["delete /my-team/teams"]);
        request.mockReset();
        answers(new Error("down"));
        expect((await remove()).status).toBe(502);
    });

    it("answers 502 when the account step fails, and can be repeated", async () => {
        answers(204, 503);
        expect((await remove()).status).toBe(502);
        answers(204, 204);
        expect((await remove()).status).toBe(204);
    });

    it("an account already deleted counts as done", async () => {
        answers(204, 404);
        expect((await remove()).status).toBe(204);
    });

    it("without an account there are no teams to delete", async () => {
        getToken.mockResolvedValue({ jwt: "backend-token" });
        answers(404);
        expect((await remove()).status).toBe(204);
        expect(steps()).toEqual(["delete /users/me"]);
    });

    it("needs a session", async () => {
        getToken.mockResolvedValue(null);
        expect((await remove()).status).toBe(401);
        expect(request).not.toHaveBeenCalled();
    });
});

describe("/api/account/photo", () => {
    it("forwards the file unchanged to user_api", async () => {
        answers(204);
        const file = Buffer.from([0xff, 0xd8, 0xff, 0x00, 0x10]);
        const response = await photo.PUT(new NextRequest("http://localhost/api/account/photo", {
            method: "PUT", headers: { "content-type": "image/jpeg" }, body: file,
        }));
        expect(response.status).toBe(204);
        const [sent] = request.mock.calls[0];
        expect(`${sent.method} ${sent.url}`).toBe("put /users/me/photo");
        expect(Buffer.compare(Buffer.from(sent.data), file)).toBe(0);
        expect(sent.headers["content-type"]).toBe("image/jpeg");
        expect(sent.headers.authorization).toBe("Bearer backend-token");
    });

    it("returns the photo for <img> and passes on the errors", async () => {
        request.mockResolvedValueOnce({ status: 200, data: Buffer.from("RIFF"), headers: { "content-type": "image/webp" } });
        const shown = await photo.GET(new NextRequest("http://localhost/api/account/photo?v=1"));
        expect([shown.status, shown.headers.get("content-type")]).toEqual([200, "image/webp"]);
        expect(request.mock.calls[0][0].url).toBe("/users/me/photo?v=1");
        answers(413);
        const tooBig = await photo.PUT(new NextRequest("http://localhost/api/account/photo", { method: "PUT", body: "x" }));
        expect(tooBig.status).toBe(413);
        answers(204);
        expect((await photo.DELETE(new NextRequest("http://localhost/api/account/photo", { method: "DELETE" }))).status).toBe(204);
    });
});
