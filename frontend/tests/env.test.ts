import { describe, expect, it } from "vitest";
import { configurationError, REQUIRED } from "@/lib/env.mjs";

const valid = {
    API_URL: "http://localhost:8000/api/v1",
    X_TOKEN: "test-token",
    NEXTAUTH_SECRET: "test-secret",
    NEXTAUTH_URL: "http://localhost:3000",
};

describe("configurationError", () => {
    it("accepts a complete configuration", () => {
        expect(configurationError(valid)).toBeNull();
    });

    it.each(REQUIRED)("names %s when it is missing, blank or a placeholder", (name) => {
        for (const value of [undefined, "", "   ", "change-me"]) {
            expect(configurationError({ ...valid, [name]: value })).toContain(`- ${name} is missing`);
        }
    });

    it("lists every problem at once", () => {
        const message = configurationError({});
        for (const name of REQUIRED) expect(message).toContain(name);
        expect(message).toContain(".env.example");
    });

    it("never shows the received values", () => {
        const message = configurationError({ ...valid, API_URL: "" });
        expect(message).not.toContain("test-token");
        expect(message).not.toContain("test-secret");
    });
});
