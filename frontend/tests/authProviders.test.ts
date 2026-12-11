import { afterEach, describe, expect, it, vi } from "vitest";
import { getAuthProviders } from "@/lib/authProviders";

afterEach(() => vi.unstubAllEnvs());

describe("getAuthProviders", () => {
    it("enables Google with both credentials", () => {
        vi.stubEnv("GOOGLE_CLIENT_ID", "test-id");
        vi.stubEnv("GOOGLE_CLIENT_SECRET", "test-secret");
        expect(getAuthProviders().map((provider) => provider.id)).toEqual(["google"]);
    });

    it.each([
        ["", ""],
        ["test-id", ""],
        ["", "test-secret"],
        ["test-id", "change-me"],
    ])("disables Google with id=%j and secret=%j", (id, secret) => {
        vi.stubEnv("GOOGLE_CLIENT_ID", id);
        vi.stubEnv("GOOGLE_CLIENT_SECRET", secret);
        expect(getAuthProviders()).toEqual([]);
    });
});
